"""Out-of-specification scenario simulation and risk ranking.

The probability estimates are model-based and exploratory.  The Lek production
dataset contains only released batches, so no real OOS event is available for
validating the classifier.  The dashboard must keep this limitation visible.
"""

from __future__ import annotations

import json
from dataclasses import replace

import pandas as pd

from pharma_intel.calibration import load_calibration
from pharma_intel.config import QTPP, REPORTS, SEED
from pharma_intel.simulator import (
    Formulation,
    ProcessConditions,
    default_process,
    default_virtual_formulation,
    simulate_monte_carlo,
)

SEVERITY = {
    "hardness": 4,
    "friability": 3,
    "disintegration": 3,
    "dissolution": 5,
    "weight_rsd": 2,
    "acceptance_value": 2,
    "capping": 4,
}


def _scale_api(formulation: Formulation, api: float) -> Formulation:
    data = formulation.to_dict()
    non_api = {k: v for k, v in data.items() if k.endswith("_fraction") and k != "api_fraction"}
    total = sum(float(v) for v in non_api.values())
    if total <= 0:
        raise ValueError("No non-API fractions")
    scale = (1.0 - api) / total
    for key in non_api:
        data[key] = float(data[key]) * scale
    data["api_fraction"] = api
    return Formulation(**data)


def _add_to_mcc(formulation: Formulation, delta: float) -> Formulation:
    data = formulation.to_dict()
    data["mcc_fraction"] = max(0.0, float(data["mcc_fraction"]) + delta)
    total = sum(float(v) for k, v in data.items() if k.endswith("_fraction"))
    for key in [k for k in data if k.endswith("_fraction")]:
        data[key] = float(data[key]) / total
    return Formulation(**data)


def scenarios() -> list[dict[str, object]]:
    base_f = default_virtual_formulation()
    base_p = default_process()
    return [
        {
            "id": "baseline",
            "name": "Baseline virtual tablet",
            "description": "25% paracetamol, 12 kN, 40 rpm, 40 ms dwell.",
            "formulation": base_f,
            "process": base_p,
        },
        {
            "id": "low_force",
            "name": "Low compression force",
            "description": "6 kN main compression; risk of weak tablets and high friability.",
            "formulation": base_f,
            "process": replace(base_p, force_kn=6.0),
        },
        {
            "id": "high_force",
            "name": "High compression force",
            "description": "28 kN main compression; risk of capping/lamination and slow dissolution.",
            "formulation": base_f,
            "process": replace(base_p, force_kn=28.0),
        },
        {
            "id": "high_speed",
            "name": "High turret speed",
            "description": "80 rpm; shorter dwell and higher weight variability.",
            "formulation": base_f,
            "process": replace(base_p, speed_rpm=80.0, dwell_ms=22.0),
        },
        {
            "id": "high_mgst",
            "name": "High magnesium stearate",
            "description": "2% MgSt; lubricant over-blending can reduce strength and slow dissolution.",
            "formulation": _add_to_mcc(replace(base_f, mgst_fraction=0.02), -0.01),
            "process": base_p,
        },
        {
            "id": "low_mcc",
            "name": "Low MCC / high brittle filler",
            "description": "20% MCC with the balance moved to lactose; lower compactability.",
            "formulation": _add_to_mcc(base_f, -0.20),
            "process": base_p,
        },
        {
            "id": "low_disintegrant",
            "name": "Low disintegrant",
            "description": "0.5% croscarmellose; slower disintegration and dissolution.",
            "formulation": _add_to_mcc(replace(base_f, ccs_fraction=0.005), 0.025),
            "process": base_p,
        },
        {
            "id": "high_api",
            "name": "High drug load",
            "description": "40% paracetamol; poorer compactability and higher capping risk.",
            "formulation": _scale_api(base_f, 0.40),
            "process": base_p,
        },
        {
            "id": "tooling_wear",
            "name": "Tooling wear",
            "description": "Punch diameter reduced by 0.1 mm at constant force; higher pressure.",
            "formulation": base_f,
            "process": replace(base_p, punch_diameter_mm=8.9),
        },
    ]


def _probabilities(mc: dict[str, dict[str, float]]) -> dict[str, float]:
    # Normal approximation from the Monte Carlo mean/std is used for a stable
    # probability estimate when the tails are far from the specification.
    from math import erf, sqrt

    def p_below(mean: float, sd: float, threshold: float) -> float:
        if sd <= 0:
            return 1.0 if mean < threshold else 0.0
        z = (threshold - mean) / (sd * sqrt(2))
        return 0.5 * (1 + erf(z))

    def p_above(mean: float, sd: float, threshold: float) -> float:
        return 1.0 - p_below(mean, sd, threshold)

    return {
        "hardness": min(
            1.0,
            p_below(mc["hardness_n"]["mean"], mc["hardness_n"]["std"], QTPP["hardness_min_n"])
            + p_above(mc["hardness_n"]["mean"], mc["hardness_n"]["std"], QTPP["hardness_max_n"]),
        ),
        "friability": p_above(
            mc["friability_pct"]["mean"], mc["friability_pct"]["std"], QTPP["friability_max_pct"]
        ),
        "disintegration": p_above(
            mc["disintegration_s"]["mean"],
            mc["disintegration_s"]["std"],
            QTPP["disintegration_max_s"],
        ),
        "dissolution": p_below(
            mc["dissolution_q30_pct"]["mean"],
            mc["dissolution_q30_pct"]["std"],
            QTPP["dissolution_q30_min_pct"],
        ),
        "weight_rsd": p_above(
            mc["weight_rsd_pct"]["mean"], mc["weight_rsd_pct"]["std"], QTPP["weight_rsd_max_pct"]
        ),
        "acceptance_value": p_above(
            mc["acceptance_value"]["mean"],
            mc["acceptance_value"]["std"],
            QTPP["acceptance_value_max"],
        ),
        "capping": p_above(mc["capping_risk"]["mean"], mc["capping_risk"]["std"], 0.5),
    }


def run_oos() -> dict[str, object]:
    calibration = load_calibration()
    rows: list[dict[str, object]] = []
    for scenario in scenarios():
        formulation: Formulation = scenario["formulation"]  # type: ignore[assignment]
        process: ProcessConditions = scenario["process"]  # type: ignore[assignment]
        mc = simulate_monte_carlo(
            formulation, process, n=250, seed=SEED + len(rows), calibration=calibration
        )
        probs = _probabilities(mc)
        risk = {k: probs[k] * SEVERITY[k] for k in probs}
        max_risk = max(risk.values())
        level = "high" if max_risk >= 2.0 else "medium" if max_risk >= 0.8 else "low"
        rows.append(
            {
                "id": scenario["id"],
                "name": scenario["name"],
                "description": scenario["description"],
                "formulation": formulation.to_dict(),
                "process": process.__dict__,
                "mc": mc,
                "probabilities": probs,
                "risk": risk,
                "max_risk": max_risk,
                "risk_level": level,
            }
        )

    df = pd.DataFrame(
        [
            {
                "id": r["id"],
                "name": r["name"],
                "max_risk": r["max_risk"],
                "risk_level": r["risk_level"],
                **{f"p_{k}": v for k, v in r["probabilities"].items()},
            }
            for r in rows
        ]
    ).sort_values("max_risk", ascending=False)
    out = {
        "specs": QTPP,
        "severity": SEVERITY,
        "scenarios": rows,
        "ranking": df.to_dict(orient="records"),
        "notes": [
            "Model-based probabilities; no real OOS event is available for validation.",
            "The Lek production dataset contains only released batches.",
            "Risk scores are exploratory and must not be used for batch release.",
        ],
    }
    (REPORTS / "benchmarks" / "oos.json").write_text(json.dumps(out, indent=2) + "\n")
    df.to_csv(REPORTS / "benchmarks" / "oos_ranking.csv", index=False)
    return out


if __name__ == "__main__":
    result = run_oos()
    print(pd.DataFrame(result["ranking"]).to_string(index=False))
