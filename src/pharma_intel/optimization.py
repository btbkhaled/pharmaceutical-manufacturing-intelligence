"""Multi-objective formulation/process optimization with Optuna NSGA-II.

The optimization is an in-silico exploration.  It uses the reduced-order
simulator, not a validated GMP model, and all recommendations require
experimental confirmation.
"""

from __future__ import annotations

import json
from dataclasses import asdict

import numpy as np
import optuna
import pandas as pd

from pharma_intel.calibration import load_calibration
from pharma_intel.config import QTPP, REPORTS, SEED
from pharma_intel.simulator import (
    Formulation,
    ProcessConditions,
    simulate,
    simulate_monte_carlo,
)

optuna.logging.set_verbosity(optuna.logging.WARNING)


def _build_formulation(
    mcc: float,
    lactose: float,
    dcpd: float,
    ccs: float,
    mgst: float,
    silica: float,
    api_fraction: float = QTPP["api_fraction"],
) -> Formulation:
    excipient_total = 1.0 - api_fraction - ccs - mgst - silica
    raw = np.array([mcc, lactose, dcpd], dtype=float)
    if raw.sum() <= 0:
        raw = np.array([1.0, 0.0, 0.0])
    raw = raw / raw.sum() * max(excipient_total, 0.0)
    return Formulation(
        api_fraction=api_fraction,
        mcc_fraction=float(raw[0]),
        lactose_fraction=float(raw[1]),
        dcpd_fraction=float(raw[2]),
        pgs_fraction=0.0,
        ccs_fraction=ccs,
        mgst_fraction=mgst,
        silica_fraction=silica,
    )


def _violation(result: dict[str, float]) -> float:
    v = 0.0
    if result["hardness_n"] < QTPP["hardness_min_n"]:
        v += (QTPP["hardness_min_n"] - result["hardness_n"]) / QTPP["hardness_min_n"]
    if result["hardness_n"] > QTPP["hardness_max_n"]:
        v += (result["hardness_n"] - QTPP["hardness_max_n"]) / QTPP["hardness_max_n"]
    if result["friability_pct"] > QTPP["friability_max_pct"]:
        v += result["friability_pct"] - QTPP["friability_max_pct"]
    if result["disintegration_s"] > QTPP["disintegration_max_s"]:
        v += (result["disintegration_s"] - QTPP["disintegration_max_s"]) / QTPP[
            "disintegration_max_s"
        ]
    if result["dissolution_q30_pct"] < QTPP["dissolution_q30_min_pct"]:
        v += (QTPP["dissolution_q30_min_pct"] - result["dissolution_q30_pct"]) / QTPP[
            "dissolution_q30_min_pct"
        ]
    if result["weight_rsd_pct"] > QTPP["weight_rsd_max_pct"]:
        v += result["weight_rsd_pct"] - QTPP["weight_rsd_max_pct"]
    if result["acceptance_value"] > QTPP["acceptance_value_max"]:
        v += (result["acceptance_value"] - QTPP["acceptance_value_max"]) / 10.0
    if result["capping_risk"] > 0.5:
        v += (result["capping_risk"] - 0.5)
    return float(max(0.0, v))


def run_optimization(n_trials: int = 4000) -> dict[str, object]:
    calibration = load_calibration()
    sampler = optuna.samplers.NSGAIISampler(seed=SEED, population_size=120)
    study = optuna.create_study(
        directions=["minimize", "minimize", "minimize", "minimize", "minimize"],
        sampler=sampler,
        study_name="pharma-intel-virtual-tablet",
    )

    def objective(trial: optuna.Trial) -> tuple[float, float, float, float, float]:
        mcc = trial.suggest_float("mcc", 0.15, 0.55)
        lactose = trial.suggest_float("lactose", 0.05, 0.45)
        dcpd = trial.suggest_float("dcpd", 0.0, 0.25)
        ccs = trial.suggest_float("ccs", 0.01, 0.05)
        mgst = trial.suggest_float("mgst", 0.0025, 0.02)
        silica = trial.suggest_float("silica", 0.0, 0.01)
        force = trial.suggest_float("force_kn", 8.0, 25.0)
        speed = trial.suggest_float("speed_rpm", 20.0, 80.0)
        dwell = trial.suggest_float("dwell_ms", 10.0, 80.0)

        formulation = _build_formulation(mcc, lactose, dcpd, ccs, mgst, silica)
        process = ProcessConditions(
            force_kn=force,
            precompression_kn=3.0,
            speed_rpm=speed,
            dwell_ms=dwell,
            punch_diameter_mm=9.0,
            tablet_weight_mg=300.0,
            fill_depth_mm=8.0,
        )
        result = simulate(formulation, process, calibration)
        violation = _violation(result.to_dict())
        trial.set_user_attr("formulation", formulation.to_dict())
        trial.set_user_attr("process", asdict(process))
        trial.set_user_attr("result", result.to_dict())
        trial.set_user_attr("violation", violation)
        return (
            -result.hardness_n,
            result.friability_pct,
            result.disintegration_s,
            -result.dissolution_q30_pct,
            violation,
        )

    study.optimize(objective, n_trials=n_trials, show_progress_bar=False)

    records: list[dict[str, object]] = []
    for trial in study.trials:
        if trial.state != optuna.trial.TrialState.COMPLETE:
            continue
        rec = {"trial": trial.number, **trial.params, **trial.user_attrs.get("result", {}),
               "violation": trial.user_attrs.get("violation", np.nan)}
        records.append(rec)
    trials = pd.DataFrame(records)

    # Non-dominated front in the five objective directions.
    objectives = trials[["hardness_n", "friability_pct", "disintegration_s",
                         "dissolution_q30_pct", "violation"]].to_numpy(float)
    minimize = np.column_stack(
        [-objectives[:, 0], objectives[:, 1], objectives[:, 2], -objectives[:, 3], objectives[:, 4]]
    )
    n = len(trials)
    dominated = np.zeros(n, dtype=bool)
    for i in range(n):
        if dominated[i]:
            continue
        for j in range(n):
            if i == j:
                continue
            if np.all(minimize[j] <= minimize[i]) and np.any(minimize[j] < minimize[i]):
                dominated[i] = True
                break
    pareto = trials.loc[~dominated].copy()
    feasible = pareto[pareto["violation"] <= 1e-6].copy()
    if feasible.empty:
        feasible = pareto.sort_values("violation").head(20).copy()

    # Weighted decision score for a single recommended candidate.
    feasible["score"] = (
        0.40 * feasible["hardness_n"] / 100.0
        - 0.25 * feasible["friability_pct"]
        - 0.20 * feasible["disintegration_s"] / 900.0
        + 0.15 * feasible["dissolution_q30_pct"] / 100.0
    )
    recommended = feasible.sort_values("score", ascending=False).head(10).copy()

    # Robustness of the top candidates under process / lubricant noise.
    robust_rows: list[dict[str, object]] = []
    for _, row in recommended.iterrows():
        formulation = _build_formulation(
            row["mcc"], row["lactose"], row["dcpd"], row["ccs"], row["mgst"], row["silica"]
        )
        process = ProcessConditions(
            force_kn=row["force_kn"],
            precompression_kn=3.0,
            speed_rpm=row["speed_rpm"],
            dwell_ms=row["dwell_ms"],
            punch_diameter_mm=9.0,
            tablet_weight_mg=300.0,
            fill_depth_mm=8.0,
        )
        mc = simulate_monte_carlo(formulation, process, n=100, seed=SEED + int(row["trial"]))
        robust_rows.append(
            {
                "trial": int(row["trial"]),
                "mcc": row["mcc"],
                "lactose": row["lactose"],
                "dcpd": row["dcpd"],
                "ccs": row["ccs"],
                "mgst": row["mgst"],
                "force_kn": row["force_kn"],
                "speed_rpm": row["speed_rpm"],
                "dwell_ms": row["dwell_ms"],
                "hardness_mean": mc["hardness_n"]["mean"],
                "hardness_sd": mc["hardness_n"]["std"],
                "friability_mean": mc["friability_pct"]["mean"],
                "disintegration_mean": mc["disintegration_s"]["mean"],
                "dissolution_mean": mc["dissolution_q30_pct"]["mean"],
                "capping_mean": mc["capping_risk"]["mean"],
                "robust_score": mc["hardness_n"]["mean"] / 100.0
                - 0.5 * mc["hardness_n"]["std"] / 100.0
                - 0.5 * mc["friability_pct"]["mean"]
                - 0.2 * mc["disintegration_s"]["mean"] / 900.0,
            }
        )
    robust = pd.DataFrame(robust_rows).sort_values("robust_score", ascending=False)

    out = {
        "n_trials": int(n_trials),
        "n_complete": int(len(trials)),
        "n_pareto": int(len(pareto)),
        "n_feasible_pareto": int(len(feasible)),
        "specs": QTPP,
        "recommended": recommended.to_dict(orient="records"),
        "robust": robust.to_dict(orient="records"),
        "notes": [
            "In-silico optimization only; no experimental confirmation.",
            "The virtual tablet is an illustrative formulation, not a product.",
            "The Pareto front includes the constraint-violation objective and is filtered for feasibility.",
        ],
    }
    (REPORTS / "benchmarks" / "optimization.json").write_text(json.dumps(out, indent=2) + "\n")
    trials.to_csv(REPORTS / "benchmarks" / "optimization_trials.csv", index=False)
    pareto.to_csv(REPORTS / "benchmarks" / "optimization_pareto.csv", index=False)
    robust.to_csv(REPORTS / "benchmarks" / "optimization_robust.csv", index=False)
    return out


if __name__ == "__main__":
    result = run_optimization()
    print(json.dumps({k: result[k] for k in ["n_trials", "n_pareto", "n_feasible_pareto"]}, indent=2))
    print(pd.DataFrame(result["robust"]).head(3).to_string())
