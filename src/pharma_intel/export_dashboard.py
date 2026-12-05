"""Export compact JSON artifacts for the Next.js dashboard.

Only derived, non-proprietary aggregates are written. Raw production,
excipient and formulation tables stay outside the public app.
"""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pandas as pd

from pharma_intel.calibration import load_calibration
from pharma_intel.config import DASHBOARD_DATA, DATA_PROCESSED, REPORTS
from pharma_intel.data import (
    load_benchmark_validation,
    load_fdt,
    load_lek,
    load_riga,
    load_zenodo_formulations,
    load_zenodo_rd_constants,
)
from pharma_intel.simulator import (
    default_process,
    default_virtual_formulation,
    mcs_class,
    simulate,
)

BENCH = REPORTS / "benchmarks"


def _read_json(name: str) -> dict[str, Any]:
    path = BENCH / name
    return json.loads(path.read_text()) if path.exists() else {}


def _downsample(df: pd.DataFrame, n: int, seed: int = 20261205) -> list[dict[str, Any]]:
    if len(df) > n:
        df = df.sample(n, random_state=seed)
    return df.replace([np.inf, -np.inf], np.nan).to_dict(orient="records")


def _safe_json(value: Any) -> Any:
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {str(key): _safe_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe_json(item) for item in value]
    return value


def _write(name: str, payload: Any) -> None:
    DASHBOARD_DATA.mkdir(parents=True, exist_ok=True)
    path = DASHBOARD_DATA / name
    path.write_text(json.dumps(_safe_json(payload), indent=2, default=str) + "\n")
    print(f"wrote {path.name} ({path.stat().st_size / 1024:.1f} KiB)")


def export_overview() -> dict[str, Any]:
    fdt = load_fdt()
    lek = load_lek()
    zen = load_zenodo_formulations()
    riga = load_riga()
    fdt_m = _read_json("fdt_metrics.json")
    lek_m = _read_json("lek_metrics.json")
    val = _read_json("simulator_validation.json")
    cal = load_calibration()
    default_f = default_virtual_formulation()
    default_p = default_process()
    default_r = simulate(default_f, default_p, cal)
    return {
        "headline": {
            "fdt_formulations": int(len(fdt)),
            "fdt_apis": int(fdt["api_name"].nunique()),
            "lek_batches": int(len(lek)),
            "zenodo_formulations": int(len(zen)),
            "riga_formulations": int(riga["formulation"].nunique()),
            "riga_replicates": int(len(riga)),
            "calibration_rules": 4,
            "data_budget_gb": 1.9,
            "downloaded_gb": 1.47,
        },
        "key_results": {
            "lek_tensile_mae": lek_m.get("metrics", {}).get("tbl_tensile", {}).get("xgb", {}).get("mae"),
            "lek_tensile_r2": lek_m.get("metrics", {}).get("tbl_tensile", {}).get("xgb", {}).get("r2"),
            "lek_dissolution_mae": lek_m.get("metrics", {}).get("dissolution_av", {}).get("rf", {}).get("mae"),
            "fdt_dt_mae": fdt_m.get("metrics", {}).get("disintegration", {}).get("rf", {}).get("mae"),
            "fdt_dt_r2": fdt_m.get("metrics", {}).get("disintegration", {}).get("rf", {}).get("r2"),
            "zenodo_density_r2": val.get("zenodo_lofo", {}).get("relative_density_r2"),
            "zenodo_tensile_r2": val.get("zenodo_lofo", {}).get("tensile_r2"),
            "riga_tensile_spearman": val.get("riga_external", {}).get("tensile_spearman"),
            "riga_hardness_spearman": val.get("riga_external", {}).get("hardness_spearman"),
            "riga_tensile_mae": val.get("riga_external", {}).get("tensile_mae_mpa"),
        },
        "default_virtual_tablet": {
            "formulation": default_f.to_dict(),
            "process": default_p.__dict__,
            "prediction": default_r.to_dict(),
            "mcs_class": mcs_class(default_f, default_r),
        },
        "calibration": {
            "heckel_k_loo_r2": cal.heckel_k.loo_r2,
            "heckel_a_loo_r2": cal.heckel_a.loo_r2,
            "sigma0_loo_r2": cal.sigma0.loo_r2,
            "kb_loo_r2": cal.kb.loo_r2,
            "strain_rate_exponent": cal.strain_rate_exponent,
        },
        "claims": {
            "research_use_only": True,
            "gmp_validated": False,
            "real_oos_events": False,
            "independent_riga_transfer": True,
        },
    }


def export_datasets() -> dict[str, Any]:
    fdt = load_fdt()
    lek = load_lek()
    zen = load_zenodo_formulations()
    rd = load_zenodo_rd_constants()
    riga = load_riga()
    bench = load_benchmark_validation()
    return {
        "datasets": [
            {
                "id": "lek_2022",
                "name": "Lek production batches",
                "source_type": "real_production",
                "rows": int(len(lek)),
                "columns": int(lek.shape[1]),
                "period": "2018-11 to 2021-04",
                "use": "Process → tensile strength, dissolution, weight RSD",
                "license": "Article CC BY 4.0; Figshare record lacks an explicit licence",
                "redistribution": "Derived aggregates only",
            },
            {
                "id": "zenodo_2025",
                "name": "Excipient powder and tablet characterisation",
                "source_type": "real_experimental",
                "rows": int(len(zen)),
                "columns": "13 density-pressure formulations; 12 RD parameter sets",
                "use": "Mechanistic calibration and leave-one-formulation-out validation",
                "license": "CC BY 4.0",
                "redistribution": "Derived parameters only",
            },
            {
                "id": "fdt_2023",
                "name": "Fast-disintegrating tablet formulations",
                "source_type": "literature_curated",
                "rows": int(len(fdt)),
                "columns": int(fdt.shape[1]),
                "use": "Formulation → hardness, friability, disintegration",
                "license": "CC0 1.0",
                "redistribution": "Small curated table permitted with attribution",
            },
            {
                "id": "riga_2025",
                "name": "MCC / CaHPO4 direct-compression validation",
                "source_type": "real_experimental",
                "rows": int(len(riga)),
                "columns": int(riga.shape[1]),
                "use": "External transfer test; never used for calibration",
                "license": "CC BY 4.0",
                "redistribution": "Derived tables only",
            },
            {
                "id": "natcommun_2026",
                "name": "Published digital-formulator benchmark",
                "source_type": "published_benchmark",
                "rows": int(len(bench)),
                "columns": 4,
                "use": "Independent trend benchmark; not training data",
                "license": "Source Data CC BY 4.0; full repository CC BY-NC",
                "redistribution": "Derived benchmark only",
            },
        ],
        "rd_constants_rows": int(len(rd)),
        "quality": {
            "fdt_api_imputed": int(fdt["api_name_imputed"].sum()) if "api_name_imputed" in fdt else 0,
            "fdt_missing": {
                col: float(fdt[col].isna().mean())
                for col in ["bulk_density", "tapped_density", "angle_of_repose", "thickness_mm"]
                if col in fdt
            },
            "lek_missing": {
                col: float(lek[col].isna().mean())
                for col in ["api_water", "smcc_water", "tbl_tensile", "dissolution_av"]
                if col in lek
            },
            "riga_formulations": int(riga["formulation"].nunique()),
            "benchmark_points": int(len(bench)),
        },
        "budget": {
            "download_cap_gb": 1.9,
            "core_download_gb": 1.47,
            "raw_gitignored": True,
            "public_app_contains_raw_data": False,
        },
    }


def export_simulator() -> dict[str, Any]:
    cal = load_calibration()
    val = _read_json("simulator_validation.json")
    sensitivity = _read_json("sensitivity.json")
    zen = load_zenodo_formulations()
    curves = pd.read_parquet(DATA_PROCESSED / "zenodo_curves.parquet")
    selected = ["MCC", "DCPD", "SEPISTAB", "MCC-DCPD 050-050", "MCC-DCPD-SEP 33-33-33"]
    curve_payload = {}
    for fid in selected:
        sub = curves[curves["formulation_id"] == fid].copy()
        sub = sub.iloc[:: max(1, len(sub) // 90)]
        curve_payload[fid] = {
            "pressure_mpa": sub["pressure"].round(3).tolist(),
            "density_g_cm3": sub["density"].round(4).tolist(),
            "true_density": float(zen.loc[zen["formulation_id"] == fid, "true_density"].iloc[0]),
        }
    default_f = default_virtual_formulation()
    default_p = default_process()
    grid = []
    for force in np.linspace(5, 30, 26):
        r = simulate(
            default_f,
            type(default_p)(
                force_kn=float(force),
                precompression_kn=default_p.precompression_kn,
                speed_rpm=default_p.speed_rpm,
                dwell_ms=default_p.dwell_ms,
                punch_diameter_mm=default_p.punch_diameter_mm,
                tablet_weight_mg=default_p.tablet_weight_mg,
                fill_depth_mm=default_p.fill_depth_mm,
            ),
            cal,
        )
        grid.append(
            {
                "force_kn": float(force),
                "porosity": r.porosity,
                "tensile_mpa": r.tensile_strength_mpa,
                "hardness_n": r.hardness_n,
                "friability_pct": r.friability_pct,
                "disintegration_s": r.disintegration_s,
                "dissolution_q30_pct": r.dissolution_q30_pct,
                "capping_risk": r.capping_risk,
            }
        )
    return {
        "calibration": cal.to_dict(),
        "validation": val,
        "sensitivity": sensitivity,
        "zenodo_curves": curve_payload,
        "virtual_force_grid": grid,
        "mcs": mcs_class(default_f, simulate(default_f, default_p, cal)),
    }


def export_explorer() -> dict[str, Any]:
    fdt = load_fdt()
    numeric = [
        "dose_mg",
        "tablet_weight_mg",
        "api_fraction",
        "excipient_fraction",
        "mw",
        "xlogp",
        "logs",
        "bulk_density",
        "tapped_density",
        "carr_index",
        "hausner_ratio",
        "angle_of_repose",
        "hardness",
        "friability",
        "disintegration",
    ]
    sample = fdt[numeric + ["api_name"]].dropna(subset=["hardness", "friability", "disintegration"])
    api_counts = fdt["api_name"].value_counts().head(18)
    return {
        "sample": _downsample(sample, 700),
        "ranges": {
            c: {
                "min": float(fdt[c].min()),
                "max": float(fdt[c].max()),
                "median": float(fdt[c].median()),
            }
            for c in numeric
            if c in fdt.columns
        },
        "api_counts": [{"api": str(k), "count": int(v)} for k, v in api_counts.items()],
    }


def export_lek() -> dict[str, Any]:
    metrics = _read_json("lek_metrics.json")
    intervals = _read_json("lek_intervals.json")
    classifiers = _read_json("lek_classifiers.json")
    trajectories = _read_json("lek_trajectories.json")
    pdp = _read_json("lek_pdp.json")
    preds = pd.read_csv(BENCH / "lek_predictions.csv")
    preds = preds[preds["model"] == "xgb"]
    interval_path = BENCH / "lek_tensile_intervals.csv"
    interval_df = pd.read_csv(interval_path) if interval_path.exists() else pd.DataFrame()
    return {
        "metrics": metrics,
        "predictions": _downsample(preds, 500),
        "intervals": intervals,
        "interval_points": _downsample(interval_df, 302) if len(interval_df) else [],
        "classifiers": classifiers,
        "trajectories": trajectories,
        "pdp": pdp,
    }


def export_fdt() -> dict[str, Any]:
    metrics = _read_json("fdt_metrics.json")
    preds = pd.read_csv(BENCH / "fdt_predictions.csv")
    best = metrics.get("best_model", {})
    frames = []
    for target, model in best.items():
        sub = preds[(preds["target"] == target) & (preds["model"] == model)]
        frames.append(sub)
    selected = pd.concat(frames, ignore_index=True) if frames else preds.head(0)
    return {
        "metrics": metrics,
        "predictions": _downsample(selected, 900) if len(selected) else [],
    }


def export_optimization() -> dict[str, Any]:
    opt = _read_json("optimization.json")
    trials = pd.read_csv(BENCH / "optimization_trials.csv")
    pareto = pd.read_csv(BENCH / "optimization_pareto.csv")
    columns = [
        "trial",
        "hardness_n",
        "friability_pct",
        "disintegration_s",
        "dissolution_q30_pct",
        "force_kn",
        "mcc",
        "lactose",
        "dcpd",
        "ccs",
        "mgst",
        "speed_rpm",
        "dwell_ms",
        "violation",
    ]
    return {
        "summary": opt,
        "trials": _downsample(trials[[c for c in columns if c in trials.columns]], 900),
        "pareto": _downsample(pareto[[c for c in columns if c in pareto.columns]], 800),
        "robust": opt.get("robust", []),
        "recommended": opt.get("recommended", []),
    }


def export_oos() -> dict[str, Any]:
    return _read_json("oos.json")


def export_explainability() -> dict[str, Any]:
    lek = _read_json("lek_metrics.json")
    fdt = _read_json("fdt_metrics.json")
    return {
        "lek_shap": lek.get("shap", {}),
        "fdt_shap": fdt.get("shap", {}),
        "pdp": _read_json("lek_pdp.json"),
        "sensitivity": _read_json("sensitivity.json"),
    }



def export_benchmark() -> dict[str, Any]:
    data = load_benchmark_validation()
    return {"points": _downsample(data, 1092)}

def export_models() -> dict[str, Any]:
    fdt = _read_json("fdt_metrics.json")
    lek = _read_json("lek_metrics.json")
    classifiers = _read_json("lek_classifiers.json")
    intervals = _read_json("lek_intervals.json")
    rows = []
    for family, data, names in [
        ("FDT", fdt, {"hardness": "Hardness", "friability": "Friability", "disintegration": "Disintegration"}),
        (
            "Lek",
            lek,
            {
                "tbl_tensile": "Tensile strength",
                "dissolution_av": "Dissolution",
                "tbl_rsd_weight": "Weight RSD",
            },
        ),
    ]:
        for target, label in names.items():
            metrics = data.get("metrics", {}).get(target, {})
            baseline = metrics.get("dummy", {}).get("mae")
            best = data.get("best_model", {}).get(target)
            for model, values in metrics.items():
                rows.append(
                    {
                        "family": family,
                        "target": target,
                        "label": label,
                        "model": model,
                        "mae": values.get("mae"),
                        "mae_ci_low": values.get("mae_ci_low"),
                        "mae_ci_high": values.get("mae_ci_high"),
                        "r2": values.get("r2"),
                        "r2_ci_low": values.get("r2_ci_low"),
                        "r2_ci_high": values.get("r2_ci_high"),
                        "spearman": values.get("spearman"),
                        "baseline_mae": baseline,
                        "best": model == best,
                    }
                )
    return {"leaderboard": rows, "classifiers": classifiers, "intervals": intervals}


def export_methods() -> dict[str, Any]:
    return {
        "equations": [
            {"name": "Heckel densification", "latex": r"\\ln(1/(1-D)) = K P + A"},
            {"name": "Ryshkewitch–Duckworth", "latex": r"\\sigma_t = \\sigma_0 e^{-k_b \\varepsilon}"},
            {"name": "Fell–Newton hardness", "latex": r"\\sigma_t = 2F/(\\pi D t)"},
            {"name": "Weibull dissolution", "latex": r"Q(t) = Q_\\infty(1-e^{-(t/\\tau)^\\beta})"},
            {"name": "USP <905> acceptance value", "latex": r"AV = |M-\\bar X| + k s"},
        ],
        "validation_roadmap": [
            "3 robust candidates + 1 control",
            "3 compression forces (8, 14, 20 kN)",
            "3 replicates per condition (~76 tablets)",
            "weight, thickness, diameter, hardness, friability, DT, Q30",
            "pre-registered limits; mixed-model analysis",
        ],
        "limitations": [
            "No GMP validation or regulatory submission.",
            "Riga absolute tensile transfer fails (MAE 5.9 MPa).",
            "FDT hardness and friability do not beat the mean baseline.",
            "Lek is one product family; only released batches.",
            "Dissolution virtual profile is illustrative.",
            "No real OOS events; probability ranking is exploratory.",
            "Capping index is a heuristic, not a failure criterion.",
            "SHAP is attribution, not causation.",
        ],
        "budget": {
            "downloaded_gb": 1.47,
            "cap_gb": 1.9,
            "zenodo_full_gb": 16.9,
        },
    }


def main() -> None:
    payloads = {
        "overview.json": export_overview(),
        "datasets.json": export_datasets(),
        "simulator.json": export_simulator(),
        "explorer.json": export_explorer(),
        "lek.json": export_lek(),
        "fdt.json": export_fdt(),
        "optimization.json": export_optimization(),
        "oos.json": export_oos(),
        "explainability.json": export_explainability(),
        "models.json": export_models(),
        "benchmark.json": export_benchmark(),
        "methods.json": export_methods(),
    }
    for name, payload in payloads.items():
        _write(name, payload)
    print(f"Dashboard data: {DASHBOARD_DATA}")


if __name__ == "__main__":
    main()
