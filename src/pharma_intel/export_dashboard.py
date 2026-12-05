"""Export compact JSON artifacts for the Streamlit dashboard.

Only derived, non-proprietary aggregates are written to ``app/data``.  Raw
production, excipient and formulation tables remain outside the public app.
"""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from pharma_intel.calibration import load_calibration
from pharma_intel.config import APP_DATA, DATA_PROCESSED, REPORTS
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
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def _downsample(df: pd.DataFrame, n: int, seed: int = 20261205) -> list[dict[str, Any]]:
    if len(df) > n:
        df = df.sample(n, random_state=seed)
    return df.replace([np.inf, -np.inf], np.nan).to_dict(orient="records")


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
    zen = load_zenodo_formulations()
    curves = pd.read_parquet(DATA_PROCESSED / "zenodo_curves.parquet")
    selected = ["MCC", "DCPD", "SEPISTAB", "MCC-DCPD 050-050", "MCC-DCPD-SEP 33-33-33"]
    curve_payload = {}
    for fid in selected:
        sub = curves[curves["formulation_id"] == fid].copy()
        sub = sub.iloc[:: max(1, len(sub) // 80)]
        curve_payload[fid] = {
            "pressure_mpa": sub["pressure"].round(3).tolist(),
            "density_g_cm3": sub["density"].round(4).tolist(),
            "true_density": float(zen.loc[zen["formulation_id"] == fid, "true_density"].iloc[0]),
        }
    default_f = default_virtual_formulation()
    default_p = default_process()
    force_grid = np.linspace(5, 30, 26)
    grid = []
    for force in force_grid:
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
    return {
        "sample": _downsample(sample, 600),
        "ranges": {
            c: {
                "min": float(fdt[c].min()),
                "max": float(fdt[c].max()),
                "median": float(fdt[c].median()),
            }
            for c in numeric
            if c in fdt.columns
        },
    }


def export_lek() -> dict[str, Any]:
    metrics = _read_json("lek_metrics.json")
    preds = pd.read_csv(BENCH / "lek_predictions.csv")
    preds = preds[preds["model"] == "xgb"]
    return {
        "metrics": metrics,
        "predictions": _downsample(preds, 500),
        "features": metrics.get("features_numeric", [])[:25],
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
        "predictions": _downsample(selected, 700) if len(selected) else [],
    }

def export_optimization() -> dict[str, Any]:
    opt = _read_json("optimization.json")
    trials = pd.read_csv(BENCH / "optimization_trials.csv")
    columns = [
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
    trial_payload = _downsample(trials[[c for c in columns if c in trials.columns]], 900)
    return {"summary": opt, "trials": trial_payload}


def export_oos() -> dict[str, Any]:
    return _read_json("oos.json")


def main() -> None:
    APP_DATA.mkdir(parents=True, exist_ok=True)
    payloads = {
        "overview.json": export_overview(),
        "datasets.json": export_datasets(),
        "simulator.json": export_simulator(),
        "explorer.json": export_explorer(),
        "lek.json": export_lek(),
        "fdt.json": export_fdt(),
        "optimization.json": export_optimization(),
        "oos.json": export_oos(),
        "fdt_metrics.json": _read_json("fdt_metrics.json"),
        "lek_metrics.json": _read_json("lek_metrics.json"),
    }
    for name, payload in payloads.items():
        (APP_DATA / name).write_text(json.dumps(payload, indent=2, default=str) + "\n")
        print(f"wrote {APP_DATA / name} ({len(json.dumps(payload)) / 1024:.1f} KiB)")
    print(f"Dashboard data: {APP_DATA}")


if __name__ == "__main__":
    main()
