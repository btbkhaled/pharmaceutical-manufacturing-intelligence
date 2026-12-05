"""Quality prediction models with leakage-resistant validation.

Two real-data regimes are modelled separately:

* FDT: 1,982 literature-curated formulations, grouped by API.  Features are
  formulation and powder properties only; no tablet result is used as input.
* Lek: 1,005 production batches, split temporally.  Features are incoming
  material properties and compression-process signals; post-compression tablet
  measurements, coating results, yields and release results are excluded.

The models are intentionally conventional (Ridge, Random Forest, XGBoost) and
are compared against a mean baseline.  Small-data uncertainty is reported.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import joblib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

from pharma_intel.config import APP_DATA, REPORTS, SEED
from pharma_intel.data import load_fdt, load_lek

FDT_TARGETS = {
    "hardness": "Reported tablet hardness",
    "friability": "Friability (%)",
    "disintegration": "Disintegration time (s)",
}

LEK_TARGETS = {
    "tbl_tensile": "Tablet tensile strength (MPa)",
    "dissolution_av": "Drug release average (%)",
    "tbl_rsd_weight": "Tablet weight RSD (%)",
}


@dataclass
class ModelResult:
    target: str
    model: str
    metrics: dict[str, float]
    predictions: pd.DataFrame


def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mask = np.isfinite(y_true) & np.isfinite(y_pred)
    y_true, y_pred = y_true[mask], y_pred[mask]
    if len(y_true) < 2:
        return {"mae": np.nan, "rmse": np.nan, "r2": np.nan, "spearman": np.nan, "n": len(y_true)}
    rng = np.random.default_rng(SEED)
    maes: list[float] = []
    r2s: list[float] = []
    for _ in range(400):
        idx = rng.integers(0, len(y_true), len(y_true))
        if len(np.unique(y_true[idx])) < 2:
            continue
        maes.append(float(mean_absolute_error(y_true[idx], y_pred[idx])))
        r2s.append(float(r2_score(y_true[idx], y_pred[idx])))
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "mae_ci_low": float(np.quantile(maes, 0.025)) if maes else np.nan,
        "mae_ci_high": float(np.quantile(maes, 0.975)) if maes else np.nan,
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "r2": float(r2_score(y_true, y_pred)),
        "r2_ci_low": float(np.quantile(r2s, 0.025)) if r2s else np.nan,
        "r2_ci_high": float(np.quantile(r2s, 0.975)) if r2s else np.nan,
        "spearman": float(spearmanr(y_true, y_pred).statistic),
        "n": int(len(y_true)),
    }


def _fdt_features(df: pd.DataFrame) -> list[str]:
    exclude = {
        "api_name",
        "api_name_imputed",
        "hardness",
        "hardness_unit",
        "friability",
        "disintegration",
        "source_type",
        "dataset_id",
        "drug_content",
        "water_absorption",
    }
    return [
        c
        for c in df.columns
        if c not in exclude
        and pd.api.types.is_numeric_dtype(df[c])
        and c not in {"hardness", "friability", "disintegration"}
    ]


def _lek_features(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    exclude_prefix = (
        "tbl_",
        "fct_",
        "dissolution_",
        "impurity",
        "impurities_",
        "resodual_",
        "batch_yield",
    )
    exclude = {
        "batch",
        "start",
        "date",
        "code",
        "strength",
        "api_code",
        "api_batch",
        "smcc_batch",
        "lactose_batch",
        "starch_batch",
        "dataset_id",
        "source_type",
        *LEK_TARGETS.keys(),
    }
    numeric: list[str] = []
    categorical: list[str] = []
    for col in df.columns:
        if col in exclude or col.startswith(exclude_prefix):
            continue
        if col in {"code", "strength", "weekend"}:
            categorical.append(col)
        elif pd.api.types.is_numeric_dtype(df[col]):
            numeric.append(col)
    return numeric, categorical


def _pipeline(
    numeric: list[str],
    categorical: list[str],
    model: str,
    *,
    seed: int = SEED,
) -> Pipeline:
    transformers: list[tuple[str, Any, list[str]]] = [
        (
            "num",
            Pipeline(
                [
                    ("impute", SimpleImputer(strategy="median")),
                    ("scale", StandardScaler()),
                ]
            ),
            numeric,
        )
    ]
    if categorical:
        transformers.append(
            (
                "cat",
                Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical,
            )
        )
    pre = ColumnTransformer(transformers, remainder="drop")
    if model == "dummy":
        estimator: Any = DummyRegressor(strategy="mean")
    elif model == "ridge":
        estimator = Ridge(alpha=2.0)
    elif model == "rf":
        estimator = RandomForestRegressor(
            n_estimators=500,
            min_samples_leaf=3,
            max_features=0.7,
            random_state=seed,
            n_jobs=-1,
        )
    elif model == "xgb":
        estimator = XGBRegressor(
            n_estimators=500,
            max_depth=4,
            learning_rate=0.04,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=2.0,
            min_child_weight=2,
            random_state=seed,
            n_jobs=4,
            objective="reg:squarederror",
        )
    else:
        raise ValueError(f"Unknown model: {model}")
    return Pipeline([("pre", pre), ("model", estimator)])


def _group_cv(
    df: pd.DataFrame,
    target: str,
    numeric: list[str],
    categorical: list[str],
    groups: pd.Series,
    model_name: str,
    n_splits: int = 5,
) -> ModelResult:
    data = df.dropna(subset=[target]).reset_index(drop=True)
    groups = groups.loc[data.index].reset_index(drop=True)
    cv = GroupKFold(n_splits=n_splits)
    oof = np.full(len(data), np.nan)
    for train_idx, test_idx in cv.split(data, groups=groups):
        pipe = _pipeline(numeric, categorical, model_name)
        pipe.fit(data.loc[train_idx, numeric + categorical], data.loc[train_idx, target])
        oof[test_idx] = pipe.predict(data.loc[test_idx, numeric + categorical])
    preds = pd.DataFrame(
        {
            "row_id": data.index,
            "group": groups,
            "observed": data[target],
            "predicted": oof,
            "model": model_name,
            "target": target,
        }
    )
    return ModelResult(target=target, model=model_name, metrics=_metrics(data[target], oof), predictions=preds)


def train_fdt() -> dict[str, Any]:
    fdt = load_fdt()
    numeric = _fdt_features(fdt)
    groups = fdt["api_name"].astype(str)
    results: list[ModelResult] = []
    for target in FDT_TARGETS:
        for model in ("dummy", "ridge", "rf", "xgb"):
            results.append(_group_cv(fdt, target, numeric, [], groups, model))
    metrics: dict[str, dict[str, dict[str, float]]] = {}
    for target in FDT_TARGETS:
        metrics[target] = {
            r.model: r.metrics for r in results if r.target == target
        }
    preds = pd.concat([r.predictions for r in results], ignore_index=True)
    preds.to_csv(REPORTS / "benchmarks" / "fdt_predictions.csv", index=False)

    best: dict[str, str] = {}
    baseline_beaten: dict[str, bool] = {}
    for target in FDT_TARGETS:
        non_dummy = min(
            (m for m in metrics[target] if m != "dummy"),
            key=lambda m: metrics[target][m]["mae"],
        )
        baseline_beaten[target] = metrics[target][non_dummy]["mae"] < metrics[target]["dummy"]["mae"]
        best[target] = non_dummy if baseline_beaten[target] else "dummy"
    # Refit the selected model on all data for the interactive surrogate.
    for target in FDT_TARGETS:
        pipe = _pipeline(numeric, [], best[target])
        pipe.fit(fdt[numeric], fdt[target])
        joblib.dump(pipe, REPORTS / "models" / f"fdt_{target}_model.joblib")

    # SHAP on the full-data XGBoost model.  A sample keeps the artifact small.
    shap_payload: dict[str, Any] = {}
    try:
        import shap

        for target in FDT_TARGETS:
            pipe = _pipeline(numeric, [], "xgb")
            pipe.fit(fdt[numeric], fdt[target])
            pre = pipe.named_steps["pre"]
            model = pipe.named_steps["model"]
            sample = fdt[numeric].sample(min(300, len(fdt)), random_state=SEED)
            transformed = pre.transform(sample)
            explainer = shap.TreeExplainer(model)
            values = explainer.shap_values(transformed)
            if isinstance(values, list):
                values = values[0]
            mean_abs = np.abs(values).mean(axis=0)
            names = pre.get_feature_names_out()
            order = np.argsort(mean_abs)[::-1][:20]
            shap_payload[target] = [
                {"feature": str(names[i]), "mean_abs_shap": float(mean_abs[i])}
                for i in order
            ]
    except Exception as exc:  # pragma: no cover - SHAP is optional at runtime
        shap_payload["error"] = repr(exc)

    out = {
        "targets": FDT_TARGETS,
        "n_rows": int(len(fdt)),
        "n_apis": int(fdt["api_name"].nunique()),
        "features": numeric,
        "metrics": metrics,
        "best_model": best,
        "baseline_beaten": baseline_beaten,
        "shap": shap_payload,
        "notes": [
            "GroupKFold by API; no formulation from a held-out API appears in training.",
            "Hardness units are heterogeneous across source papers; absolute hardness claims are avoided.",
            "Features exclude tablet hardness, friability, disintegration and drug content.",
        ],
    }
    (REPORTS / "benchmarks" / "fdt_metrics.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def train_lek() -> dict[str, Any]:
    lek = load_lek().sort_values(["date", "batch"]).reset_index(drop=True)
    numeric, categorical = _lek_features(lek)
    split = int(len(lek) * 0.7)
    train, test = lek.iloc[:split], lek.iloc[split:]
    metrics: dict[str, Any] = {}
    preds_all: list[pd.DataFrame] = []
    best: dict[str, str] = {}
    baseline_beaten: dict[str, bool] = {}
    for target in LEK_TARGETS:
        metrics[target] = {}
        for model in ("dummy", "ridge", "rf", "xgb"):
            pipe = _pipeline(numeric, categorical, model)
            pipe.fit(train[numeric + categorical], train[target])
            pred = pipe.predict(test[numeric + categorical])
            metrics[target][model] = _metrics(test[target].to_numpy(float), pred)
            preds_all.append(
                pd.DataFrame(
                    {
                        "batch": test["batch"].to_numpy(),
                        "date": test["date"].astype(str).to_numpy(),
                        "observed": test[target].to_numpy(float),
                        "predicted": pred,
                        "model": model,
                        "target": target,
                    }
                )
            )
        non_dummy = min(
            (m for m in metrics[target] if m != "dummy"),
            key=lambda m: metrics[target][m]["mae"],
        )
        baseline_beaten[target] = metrics[target][non_dummy]["mae"] < metrics[target]["dummy"]["mae"]
        best[target] = non_dummy if baseline_beaten[target] else "dummy"
        pipe = _pipeline(numeric, categorical, best[target])
        pipe.fit(lek[numeric + categorical], lek[target])
        joblib.dump(pipe, REPORTS / "models" / f"lek_{target}_model.joblib")

    preds = pd.concat(preds_all, ignore_index=True)
    preds.to_csv(REPORTS / "benchmarks" / "lek_predictions.csv", index=False)

    # Secondary grouped CV by product code for the best model, to expose
    # whether temporal performance is driven by product-family memorisation.
    grouped: dict[str, Any] = {}
    for target in LEK_TARGETS:
        model_name = best[target]
        result = _group_cv(lek, target, numeric, categorical, lek["code"].astype(str), model_name)
        grouped[target] = result.metrics

    shap_payload: dict[str, Any] = {}
    try:
        import shap

        for target in LEK_TARGETS:
            pipe = _pipeline(numeric, categorical, "xgb")
            pipe.fit(lek[numeric + categorical], lek[target])
            pre = pipe.named_steps["pre"]
            model = pipe.named_steps["model"]
            sample = lek[numeric + categorical].sample(min(300, len(lek)), random_state=SEED)
            transformed = pre.transform(sample)
            explainer = shap.TreeExplainer(model)
            values = explainer.shap_values(transformed)
            if isinstance(values, list):
                values = values[0]
            mean_abs = np.abs(values).mean(axis=0)
            names = pre.get_feature_names_out()
            order = np.argsort(mean_abs)[::-1][:20]
            shap_payload[target] = [
                {"feature": str(names[i]), "mean_abs_shap": float(mean_abs[i])}
                for i in order
            ]
    except Exception as exc:  # pragma: no cover
        shap_payload["error"] = repr(exc)

    out = {
        "targets": LEK_TARGETS,
        "n_rows": int(len(lek)),
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "split": "temporal 70/30 by month and batch",
        "features_numeric": numeric,
        "features_categorical": categorical,
        "metrics": metrics,
        "grouped_cv": grouped,
        "best_model": best,
        "baseline_beaten": baseline_beaten,
        "shap": shap_payload,
        "notes": [
            "Post-compression tablet, coating, yield and release columns are excluded from features.",
            "Primary evaluation is a forward-in-time 70/30 split.",
            "Grouped CV by product code is reported as a secondary stress test.",
        ],
    }
    (REPORTS / "benchmarks" / "lek_metrics.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def main() -> None:
    APP_DATA.mkdir(parents=True, exist_ok=True)
    (REPORTS / "benchmarks").mkdir(parents=True, exist_ok=True)
    (REPORTS / "models").mkdir(parents=True, exist_ok=True)
    fdt = train_fdt()
    lek = train_lek()
    print("FDT best:", fdt["best_model"])
    for target, models in fdt["metrics"].items():
        print(target, {k: round(v["mae"], 3) for k, v in models.items()})
    print("Lek best:", lek["best_model"])
    for target, models in lek["metrics"].items():
        print(target, {k: round(v["mae"], 3) for k, v in models.items()})


if __name__ == "__main__":
    main()
