"""Independent validation of the reduced-order simulator.

Two evaluations are reported:

1. Leave-one-formulation-out (LOFO) on the 13 Zenodo MCC/DCPD/PGS
   density-pressure formulations.  The mixture rules are refitted without the
   held-out formulation, then used to predict its relative density and
   Ryshkewitch-Duckworth tensile strength.
2. External transfer to the five Riga MCC/CaHPO4 formulations.  The simulator
   is calibrated only on Zenodo and never sees the Riga tensile/hardness data
   during calibration.

The second test is deliberately hard: it changes the calcium phosphate grade,
the punch geometry and the process window.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import HuberRegressor, LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

from pharma_intel.calibration import load_calibration
from pharma_intel.config import DATA_PROCESSED, REPORTS
from pharma_intel.data import load_riga, load_zenodo_formulations, load_zenodo_rd_constants
from pharma_intel.simulator import Formulation, ProcessConditions, simulate


def _fit_predict(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target: str,
    *,
    log_scale: bool,
    robust: bool = False,
) -> np.ndarray:
    cols = ["mcc_fraction", "dcpd_fraction", "pgs_fraction"]
    x_train = train[cols].to_numpy(float)
    y_train = train[target].to_numpy(float)
    if log_scale:
        y_train = np.log(y_train)
    model = HuberRegressor(max_iter=2000, epsilon=1.35) if robust else LinearRegression()
    model.fit(x_train, y_train)
    pred = model.predict(test[cols].to_numpy(float))
    return np.exp(pred) if log_scale else pred


def validate_zenodo() -> tuple[dict[str, float], pd.DataFrame]:
    forms = load_zenodo_formulations()
    rd = load_zenodo_rd_constants()
    curves = pd.read_parquet(DATA_PROCESSED / "zenodo_curves.parquet")

    rows: list[dict[str, float | str]] = []
    for fid in forms["formulation_id"]:
        train = forms[forms["formulation_id"] != fid]
        test = forms[forms["formulation_id"] == fid]
        if len(test) != 1 or len(train) < 6:
            continue
        k = float(_fit_predict(train, test, "heckel_k", log_scale=True)[0])
        a = float(_fit_predict(train, test, "heckel_a", log_scale=False)[0])
        sub = curves[curves["formulation_id"] == fid]
        rho = float(test["true_density"].iloc[0])
        observed = sub["density"].to_numpy(float) / rho
        pressure = sub["pressure"].to_numpy(float)
        predicted = 1.0 - np.exp(-(k * pressure + a))
        mask = (
            np.isfinite(observed)
            & np.isfinite(predicted)
            & (pressure > 0.5)
            & (observed > 0.02)
            & (observed < 0.995)
        )
        for obs, pred in zip(observed[mask], predicted[mask], strict=False):
            rows.append({"formulation_id": fid, "observed": float(obs), "predicted": float(pred)})

    pred = pd.DataFrame(rows)
    metrics = {
        "relative_density_mae": float(mean_absolute_error(pred["observed"], pred["predicted"])),
        "relative_density_r2": float(r2_score(pred["observed"], pred["predicted"])),
        "relative_density_spearman": float(spearmanr(pred["observed"], pred["predicted"]).statistic),
        "n_points": int(len(pred)),
        "n_formulations": int(pred["formulation_id"].nunique()),
    }

    # Parameter-level tensile evaluation at a fixed porosity of 0.15.
    tensile_rows: list[dict[str, float | str]] = []
    for fid in rd["mcc_fraction"].index:
        test = rd.loc[[fid]]
        train = rd.drop(index=fid)
        sigma = float(_fit_predict(train, test, "sigma0_diam", log_scale=True, robust=True)[0])
        kb = float(_fit_predict(train, test, "kb_diam", log_scale=True, robust=True)[0])
        obs_sigma = float(test["sigma0_diam"].iloc[0])
        obs_kb = float(test["kb_diam"].iloc[0])
        tensile_rows.append(
            {
                "observed": obs_sigma * np.exp(-obs_kb * 0.15),
                "predicted": sigma * np.exp(-kb * 0.15),
            }
        )
    tensile = pd.DataFrame(tensile_rows)
    metrics.update(
        {
            "tensile_mae_mpa": float(mean_absolute_error(tensile["observed"], tensile["predicted"])),
            "tensile_r2": float(r2_score(tensile["observed"], tensile["predicted"])),
            "tensile_spearman": float(spearmanr(tensile["observed"], tensile["predicted"]).statistic),
            "tensile_n": int(len(tensile)),
        }
    )
    return metrics, pred


def validate_riga() -> tuple[dict[str, float], pd.DataFrame]:
    riga = load_riga()
    cal = load_calibration()
    rows: list[dict[str, float | str]] = []
    for _, row in riga.iterrows():
        force = row.get("lower_punch_peak_force_kn")
        tensile = row.get("tensile_strength_mpa")
        hardness = row.get("hardness_n")
        weight = row.get("weight_mg")
        diameter = row.get("diameter_mm")
        dwell = row.get("dwell_time_90_pct_of_force_ms")
        if not all(np.isfinite(v) for v in [force, tensile, hardness, weight, diameter, dwell]):
            continue
        formulation = Formulation(
            api_fraction=0.0,
            mcc_fraction=float(row["mcc_fraction"]),
            lactose_fraction=0.0,
            dcpd_fraction=float(row["dcpa_fraction"]),
            pgs_fraction=0.0,
            ccs_fraction=0.0,
            mgst_fraction=0.0,
            silica_fraction=0.0,
            api_name="none",
            api_solubility_mg_ml=0.0,
            api_true_density=2.438,
        )
        process = ProcessConditions(
            force_kn=float(force),
            precompression_kn=2.0,
            speed_rpm=40.0,
            dwell_ms=float(dwell),
            punch_diameter_mm=float(diameter),
            tablet_weight_mg=float(weight),
            fill_depth_mm=8.0,
        )
        result = simulate(formulation, process, cal)
        rows.append(
            {
                "formulation": row["formulation"],
                "force_kn": float(force),
                "observed_tensile": float(tensile),
                "predicted_tensile": result.tensile_strength_mpa,
                "observed_hardness": float(hardness),
                "predicted_hardness": result.hardness_n,
                "observed_porosity": 1.0 - float(row["solid_fraction_pct"]) / 100.0,
                "predicted_porosity": result.porosity,
            }
        )
    pred = pd.DataFrame(rows)
    metrics = {
        "n_rows": int(len(pred)),
        "n_formulations": int(pred["formulation"].nunique()),
        "tensile_mae_mpa": float(mean_absolute_error(pred["observed_tensile"], pred["predicted_tensile"])),
        "tensile_r2": float(r2_score(pred["observed_tensile"], pred["predicted_tensile"])),
        "tensile_spearman": float(spearmanr(pred["observed_tensile"], pred["predicted_tensile"]).statistic),
        "hardness_mae_n": float(mean_absolute_error(pred["observed_hardness"], pred["predicted_hardness"])),
        "hardness_r2": float(r2_score(pred["observed_hardness"], pred["predicted_hardness"])),
        "hardness_spearman": float(spearmanr(pred["observed_hardness"], pred["predicted_hardness"]).statistic),
        "porosity_mae": float(mean_absolute_error(pred["observed_porosity"], pred["predicted_porosity"])),
        "porosity_r2": float(r2_score(pred["observed_porosity"], pred["predicted_porosity"])),
    }
    return metrics, pred


def run_validation() -> dict[str, object]:
    zen_metrics, zen_pred = validate_zenodo()
    riga_metrics, riga_pred = validate_riga()
    out = {
        "zenodo_lofo": zen_metrics,
        "riga_external": riga_metrics,
        "notes": [
            "Zenodo LOFO refits the mixture rules without the held-out formulation.",
            "Riga is a true external transfer: no Riga tensile or hardness data enter calibration.",
            "The Riga material is CaHPO4, mapped to the chemically similar DCPD anchor.",
            "These are small-data evaluations; confidence intervals are wide and are reported in the dashboard.",
        ],
    }
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "benchmarks").mkdir(parents=True, exist_ok=True)
    (REPORTS / "benchmarks" / "simulator_validation.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    zen_pred.to_csv(REPORTS / "benchmarks" / "zenodo_lofo_predictions.csv", index=False)
    riga_pred.to_csv(REPORTS / "benchmarks" / "riga_predictions.csv", index=False)
    return out


if __name__ == "__main__":
    result = run_validation()
    print(json.dumps(result, indent=2))
