"""Additional evidence artifacts for the public dashboard.

This module adds four things that are useful for communication without weakening
the scientific claims:

* temporal conformal intervals for Lek tensile strength;
* proxy risk classifiers (low tensile / high weight RSD) with ROC curves;
* real process trajectories for three production batches;
* global Sobol sensitivity indices for the virtual tablet simulator;
* partial-dependence profiles for the top Lek tensile features.

Proxy classifiers are explicitly labelled as proxies: the released-batch dataset
contains no real OOS event.
"""

from __future__ import annotations

import json
import zipfile
from typing import Any

import joblib
import numpy as np
import pandas as pd
from scipy.stats import qmc
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import KFold
from xgboost import XGBClassifier

from pharma_intel.calibration import load_calibration
from pharma_intel.config import DATA_RAW, REPORTS, SEED
from pharma_intel.data import load_lek
from pharma_intel.models import _lek_features, _pipeline
from pharma_intel.simulator import Formulation, ProcessConditions, simulate

BENCH = REPORTS / "benchmarks"
MODELS = REPORTS / "models"


def _train_test(lek: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    split = int(len(lek) * 0.7)
    return lek.iloc[:split].copy(), lek.iloc[split:].copy()


def conformal_tensile() -> dict[str, Any]:
    lek = load_lek().sort_values(["date", "batch"]).reset_index(drop=True)
    numeric, categorical = _lek_features(lek)
    train, test = _train_test(lek)
    target = "tbl_tensile"
    residuals: list[float] = []
    kf = KFold(n_splits=5, shuffle=False)
    for fit_idx, cal_idx in kf.split(train):
        pipe = _pipeline(numeric, categorical, "xgb")
        pipe.fit(train.iloc[fit_idx][numeric + categorical], train.iloc[fit_idx][target])
        pred = pipe.predict(train.iloc[cal_idx][numeric + categorical])
        residuals.extend(np.abs(train.iloc[cal_idx][target].to_numpy(float) - pred).tolist())
    q = float(np.quantile(residuals, 0.90))
    pipe = _pipeline(numeric, categorical, "xgb")
    pipe.fit(train[numeric + categorical], train[target])
    pred = pipe.predict(test[numeric + categorical])
    lower = pred - q
    upper = pred + q
    covered = (test[target].to_numpy(float) >= lower) & (test[target].to_numpy(float) <= upper)
    out = pd.DataFrame(
        {
            "batch": test["batch"].to_numpy(),
            "date": test["date"].astype(str).to_numpy(),
            "observed": test[target].to_numpy(float),
            "predicted": pred,
            "lower": lower,
            "upper": upper,
            "width": upper - lower,
            "covered": covered,
        }
    )
    out.to_csv(BENCH / "lek_tensile_intervals.csv", index=False)
    metrics = {
        "method": "5-fold cross-conformal on the training period; 90% target coverage",
        "q90_abs_residual": q,
        "coverage": float(np.mean(covered)),
        "mean_width_mpa": float(np.mean(upper - lower)),
        "n_test": int(len(out)),
    }
    (BENCH / "lek_intervals.json").write_text(json.dumps(metrics, indent=2) + "\n")
    return metrics


def _classifier_pipeline(numeric: list[str], categorical: list[str]) -> Any:
    from sklearn.compose import ColumnTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    transformers: list[tuple[str, Any, list[str]]] = [
        (
            "num",
            Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]),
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
    model = XGBClassifier(
        n_estimators=400,
        max_depth=3,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_lambda=2.0,
        min_child_weight=2,
        random_state=SEED,
        n_jobs=4,
        eval_metric="logloss",
    )
    return Pipeline([("pre", pre), ("model", model)])


def proxy_classifiers() -> dict[str, Any]:
    lek = load_lek().sort_values(["date", "batch"]).reset_index(drop=True)
    numeric, categorical = _lek_features(lek)
    train, test = _train_test(lek)
    endpoints = {
        "low_tensile": ("tbl_tensile", "le", 0.10),
        "high_weight_rsd": ("tbl_rsd_weight", "ge", 0.90),
    }
    out: dict[str, Any] = {
        "note": "Proxy endpoints only. No real OOS event is available in the released-batch dataset.",
        "endpoints": {},
    }
    for name, (target, direction, quantile) in endpoints.items():
        threshold = float(train[target].quantile(quantile))
        y_train = (train[target] <= threshold if direction == "le" else train[target] >= threshold).astype(int)
        y_test = (test[target] <= threshold if direction == "le" else test[target] >= threshold).astype(int)
        if y_train.nunique() < 2 or y_test.nunique() < 2:
            continue
        pipe = _classifier_pipeline(numeric, categorical)
        pipe.fit(train[numeric + categorical], y_train)
        prob = pipe.predict_proba(test[numeric + categorical])[:, 1]
        fpr, tpr, _ = roc_curve(y_test, prob)
        precision, recall, _ = roc_curve(y_test, prob)  # placeholder shape; use PR below
        from sklearn.metrics import precision_recall_curve

        precision, recall, _ = precision_recall_curve(y_test, prob)
        step = max(1, len(fpr) // 100)
        pr_step = max(1, len(precision) // 100)
        metrics = {
            "threshold": threshold,
            "prevalence_train": float(y_train.mean()),
            "prevalence_test": float(y_test.mean()),
            "auroc": float(roc_auc_score(y_test, prob)),
            "auprc": float(average_precision_score(y_test, prob)),
            "brier": float(brier_score_loss(y_test, prob)),
            "n_test": int(len(y_test)),
        }
        out["endpoints"][name] = {
            "metrics": metrics,
            "roc": [{"fpr": float(a), "tpr": float(b)} for a, b in zip(fpr[::step], tpr[::step], strict=False)],
            "pr": [
                {"recall": float(a), "precision": float(b)}
                for a, b in zip(recall[::pr_step], precision[::pr_step], strict=False)
            ],
        }
    (BENCH / "lek_classifiers.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def process_trajectories() -> dict[str, Any]:
    lek = load_lek()
    code = 1
    sub = lek[lek["code"] == code].sort_values("tbl_tensile")
    selected = [
        sub.iloc[int(0.1 * (len(sub) - 1))],
        sub.iloc[int(0.5 * (len(sub) - 1))],
        sub.iloc[int(0.9 * (len(sub) - 1))],
    ]
    batches = {int(row["batch"]): float(row["tbl_tensile"]) for _, row in pd.DataFrame(selected).iterrows()}
    zip_path = DATA_RAW / "lek" / "process_time_series.zip"
    if not zip_path.exists():
        return {"batches": [], "note": "time-series archive not available"}
    with zipfile.ZipFile(zip_path) as zf, zf.open(f"Process/{code}.csv") as fh:
        df = pd.read_csv(
            fh,
            sep=";",
            usecols=["batch", "timestamp", "main_comp", "tbl_speed", "tbl_fill", "ejection"],
        )
    df = df[df["batch"].isin(batches)].copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    payload = []
    for batch, tensile in batches.items():
        part = df[df["batch"] == batch].sort_values("timestamp").copy()
        if part.empty:
            continue
        part = part[part["tbl_speed"] > 0]
        if part.empty:
            continue
        start = part["timestamp"].iloc[0]
        part["t"] = (part["timestamp"] - start).dt.total_seconds()
        step = max(1, len(part) // 220)
        part = part.iloc[::step]
        payload.append(
            {
                "batch": batch,
                "tensile_mpa": tensile,
                "points": [
                    {
                        "t": float(row["t"]),
                        "force_kn": float(row["main_comp"]),
                        "speed_rpm": float(row["tbl_speed"]),
                        "fill_mm": float(row["tbl_fill"]),
                        "ejection_n": float(row["ejection"]),
                    }
                    for _, row in part.iterrows()
                ],
            }
        )
    out = {"code": code, "batches": payload}
    (BENCH / "lek_trajectories.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def _build_sobol_formulation(
    force: float, mcc: float, lactose: float, mgst: float, ccs: float, dwell: float
) -> tuple[Formulation, ProcessConditions]:
    api = 0.25
    silica = 0.005
    rest = 1.0 - api - mgst - ccs - silica
    total = max(mcc + lactose, 1e-9)
    mcc_f = max(0.0, mcc / total * rest)
    lactose_f = max(0.0, rest - mcc_f)
    formulation = Formulation(
        api_fraction=api,
        mcc_fraction=mcc_f,
        lactose_fraction=lactose_f,
        dcpd_fraction=0.0,
        pgs_fraction=0.0,
        ccs_fraction=ccs,
        mgst_fraction=mgst,
        silica_fraction=silica,
    )
    process = ProcessConditions(
        force_kn=force,
        precompression_kn=3.0,
        speed_rpm=40.0,
        dwell_ms=dwell,
        punch_diameter_mm=9.0,
        tablet_weight_mg=300.0,
        fill_depth_mm=8.0,
    )
    return formulation, process


def sobol_sensitivity(n: int = 1024) -> dict[str, Any]:
    cal = load_calibration()
    names = ["force_kn", "mcc_fraction", "lactose_fraction", "mgst_fraction", "ccs_fraction", "dwell_ms"]
    # Local sensitivity around the default virtual tablet (±25%), which is the
    # operating-window question the dashboard is actually asking.
    bounds = np.array(
        [
            [9.0, 15.0],
            [0.30, 0.51],
            [0.225, 0.375],
            [0.0075, 0.0125],
            [0.0225, 0.0375],
            [30.0, 50.0],
        ]
    )
    sampler_a = qmc.Sobol(d=len(names), scramble=True, seed=SEED)
    sampler_b = qmc.Sobol(d=len(names), scramble=True, seed=SEED + 1)
    a = qmc.scale(sampler_a.random(n=n), bounds[:, 0], bounds[:, 1])
    b = qmc.scale(sampler_b.random(n=n), bounds[:, 0], bounds[:, 1])

    def evaluate(matrix: np.ndarray) -> dict[str, np.ndarray]:
        outputs: dict[str, list[float]] = {
            "hardness_n": [],
            "friability_pct": [],
            "disintegration_s": [],
            "dissolution_q30_pct": [],
        }
        for row in matrix:
            formulation, process = _build_sobol_formulation(*row)
            result = simulate(formulation, process, cal)
            outputs["hardness_n"].append(result.hardness_n)
            outputs["friability_pct"].append(result.friability_pct)
            outputs["disintegration_s"].append(result.disintegration_s)
            outputs["dissolution_q30_pct"].append(result.dissolution_q30_pct)
        return {k: np.asarray(v, dtype=float) for k, v in outputs.items()}

    fa = evaluate(a)
    fb = evaluate(b)
    results: dict[str, Any] = {}
    for output in fa:
        f_ab = []
        for i in range(len(names)):
            ab = a.copy()
            ab[:, i] = b[:, i]
            f_ab.append(evaluate(ab)[output])
        var = float(np.var(np.concatenate([fa[output], fb[output]])))
        first = []
        total = []
        for i in range(len(names)):
            if var <= 1e-12:
                first.append(0.0)
                total.append(0.0)
                continue
            first.append(float(np.mean(fb[output] * (f_ab[i] - fa[output])) / var))
            total.append(float(0.5 * np.mean((fa[output] - f_ab[i]) ** 2) / var))
        results[output] = {
            "first_order": [{"variable": name, "value": value} for name, value in zip(names, first, strict=True)],
            "total_order": [{"variable": name, "value": value} for name, value in zip(names, total, strict=True)],
        }
    out = {"n": n, "variables": names, "outputs": results,
           "note": "Saltelli/Sobol indices for the reduced-order simulator; not a causal decomposition."}
    (BENCH / "sensitivity.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def partial_dependence() -> dict[str, Any]:
    lek = load_lek().sort_values(["date", "batch"]).reset_index(drop=True)
    numeric, categorical = _lek_features(lek)
    model_path = MODELS / "lek_tbl_tensile_model.joblib"
    if not model_path.exists():
        return {}
    pipe = joblib.load(model_path)
    features = [
        "startup_tbl_fill_mean",
        "main_compforce_mean",
        "srel_production_mean",
        "cyl_height_mean",
        "starch_water",
    ]
    base = {col: (lek[col].median() if col in numeric else lek[col].mode().iloc[0]) for col in numeric + categorical}
    out: dict[str, Any] = {}
    for feature in features:
        if feature not in numeric:
            continue
        grid = np.linspace(lek[feature].quantile(0.05), lek[feature].quantile(0.95), 24)
        rows = []
        for value in grid:
            row = dict(base)
            row[feature] = float(value)
            frame = pd.DataFrame([row])[numeric + categorical]
            pred = float(pipe.predict(frame)[0])
            rows.append({"x": float(value), "y": pred})
        out[feature] = rows
    payload = {"features": out, "note": "Partial dependence at median/modal covariates; not causal."}
    (BENCH / "lek_pdp.json").write_text(json.dumps(payload, indent=2) + "\n")
    return payload


def main() -> None:
    BENCH.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    print("conformal", conformal_tensile())
    print("classifiers", list(proxy_classifiers().get("endpoints", {})))
    print("trajectories", len(process_trajectories().get("batches", [])))
    print("sobol", sobol_sensitivity()["n"])
    print("pdp", list(partial_dependence().get("features", {})))


if __name__ == "__main__":
    main()
