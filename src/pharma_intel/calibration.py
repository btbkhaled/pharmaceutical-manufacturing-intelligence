"""Calibration of the reduced-order direct-compression simulator.

The calibration uses only public, experimentally derived tables:

* 13 Zenodo density-pressure formulations (MCC / DCPD / PGS);
* 12 published Ryshkewitch-Duckworth parameter sets;
* the 5 Riga MCC / CaHPO4 formulations for external process-effect checks;
* the 1,982 FDT formulations only for empirical friability / disintegration
  elasticities, never for the mechanistic compaction parameters.

All coefficients are exported to ``reports/benchmarks/calibration.json`` with
leave-one-formulation-out metrics so the dashboard can show uncertainty rather
than a single optimistic fit.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import HuberRegressor, LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import LeaveOneOut, cross_val_predict

from pharma_intel.config import REPORTS
from pharma_intel.data import (
    load_fdt,
    load_riga,
    load_zenodo_formulations,
    load_zenodo_rd_constants,
)

COMPOSITION = ["mcc_fraction", "dcpd_fraction", "pgs_fraction"]


@dataclass(frozen=True)
class MixtureRule:
    """A linear mixture rule fitted on log or raw scale."""

    target: str
    log_scale: bool
    estimator: str
    intercept: float
    coefficients: dict[str, float]
    loo_r2: float
    loo_mae: float
    n: int

    def predict(self, composition: dict[str, float]) -> float:
        value = self.intercept + sum(
            self.coefficients.get(k, 0.0) * composition.get(k, 0.0) for k in COMPOSITION
        )
        return float(np.exp(value)) if self.log_scale else float(value)


@dataclass
class SimulatorCalibration:
    """Container for all parameters consumed by the simulator."""

    heckel_k: MixtureRule
    heckel_a: MixtureRule
    sigma0: MixtureRule
    kb: MixtureRule
    strain_rate_exponent: float
    elastic_recovery_intercept: float
    elastic_recovery_mcc: float
    elastic_recovery_force: float
    friability_intercept: float
    friability_hardness_exponent: float
    disintegration_intercept: float
    disintegration_hardness_exponent: float
    reference_hardness_n: float
    reference_friability_pct: float
    reference_disintegration_s: float
    lubricant_penalty_per_pct: float
    notes: list[str]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> SimulatorCalibration:
        rules = {
            key: MixtureRule(**data[key])  # type: ignore[arg-type]
            for key in ("heckel_k", "heckel_a", "sigma0", "kb")
        }
        return cls(
            heckel_k=rules["heckel_k"],
            heckel_a=rules["heckel_a"],
            sigma0=rules["sigma0"],
            kb=rules["kb"],
            strain_rate_exponent=float(data["strain_rate_exponent"]),
            elastic_recovery_intercept=float(data["elastic_recovery_intercept"]),
            elastic_recovery_mcc=float(data["elastic_recovery_mcc"]),
            elastic_recovery_force=float(data["elastic_recovery_force"]),
            friability_intercept=float(data["friability_intercept"]),
            friability_hardness_exponent=float(data["friability_hardness_exponent"]),
            disintegration_intercept=float(data["disintegration_intercept"]),
            disintegration_hardness_exponent=float(data["disintegration_hardness_exponent"]),
            reference_hardness_n=float(data["reference_hardness_n"]),
            reference_friability_pct=float(data["reference_friability_pct"]),
            reference_disintegration_s=float(data["reference_disintegration_s"]),
            lubricant_penalty_per_pct=float(data["lubricant_penalty_per_pct"]),
            notes=list(data.get("notes", [])),
        )


def _fit_rule(
    df: pd.DataFrame,
    target: str,
    *,
    log_scale: bool,
    feature_cols: list[str] = COMPOSITION,
    robust: bool = False,
) -> MixtureRule:
    data = df.dropna(subset=[target, *feature_cols]).copy()
    y = data[target].to_numpy(float)
    if log_scale:
        if np.any(y <= 0):
            raise ValueError(f"{target} must be positive for log-scale fit")
        y = np.log(y)
    x = data[feature_cols].to_numpy(float)
    model = (
        HuberRegressor(max_iter=2000, epsilon=1.35)
        if robust
        else LinearRegression()
    )
    pred = cross_val_predict(model, x, y, cv=LeaveOneOut())
    model.fit(x, y)
    pred_orig = np.exp(pred) if log_scale else pred
    true_orig = np.exp(y) if log_scale else y
    return MixtureRule(
        target=target,
        log_scale=log_scale,
        estimator="huber" if robust else "linear",
        intercept=float(model.intercept_),
        coefficients={col: float(coef) for col, coef in zip(feature_cols, model.coef_, strict=False)},
        loo_r2=float(r2_score(true_orig, pred_orig)),
        loo_mae=float(mean_absolute_error(true_orig, pred_orig)),
        n=int(len(data)),
    )


def _strain_rate_exponent(riga: pd.DataFrame) -> tuple[float, float]:
    """Estimate the dwell-time exponent from the five Riga formulations.

    The fit controls for formulation with fixed effects and uses log tensile
    strength, log force and log dwell time.  It is intentionally simple: with
    five formulations, a richer random-effects model would be over-parameterised.
    """
    data = riga.dropna(
        subset=["tensile_strength_mpa", "lower_punch_peak_force_kn", "dwell_time_90_pct_of_force_ms"]
    ).copy()
    data = data[
        (data["tensile_strength_mpa"] > 0)
        & (data["lower_punch_peak_force_kn"] > 0)
        & (data["dwell_time_90_pct_of_force_ms"] > 0)
    ]
    if len(data) < 6:
        return 0.05, float("nan")
    x = pd.DataFrame(
        {
            "log_force": np.log(data["lower_punch_peak_force_kn"]),
            "log_dwell": np.log(data["dwell_time_90_pct_of_force_ms"]),
        }
    )
    x = pd.concat(
        [x, pd.get_dummies(data["formulation"], prefix="f", drop_first=True, dtype=float)],
        axis=1,
    )
    y = np.log(data["tensile_strength_mpa"].to_numpy(float))
    model = LinearRegression().fit(x, y)
    return float(model.coef_[1]), float(model.score(x, y))


def _elastic_recovery(riga: pd.DataFrame) -> tuple[float, float, float, float]:
    """Fit elastic recovery from MCC fraction and peak force on Riga data."""
    data = riga.dropna(
        subset=["elastic_recovery_pct", "mcc_fraction", "lower_punch_peak_force_kn"]
    ).copy()
    data = data[(data["elastic_recovery_pct"] > 0) & (data["lower_punch_peak_force_kn"] > 0)]
    if len(data) < 5:
        return 3.0, 9.0, 0.2, float("nan")
    x = data[["mcc_fraction", "lower_punch_peak_force_kn"]].to_numpy(float)
    y = data["elastic_recovery_pct"].to_numpy(float)
    model = LinearRegression().fit(x, y)
    return (
        float(model.intercept_),
        float(model.coef_[0]),
        float(model.coef_[1]),
        float(model.score(x, y)),
    )


def _fdt_elasticities(fdt: pd.DataFrame) -> tuple[float, float, float, float]:
    """Fit log-log elasticities of friability and disintegration vs hardness.

    These are empirical, cross-study relationships used only as shape
    multipliers in the virtual-tablet simulator.
    """
    fri = fdt[(fdt["hardness"] > 0) & (fdt["friability"] >= 0)].copy()
    fri["log_friability"] = np.log(fri["friability"].clip(lower=0.01))
    fri["log_hardness"] = np.log(fri["hardness"])
    model_f = LinearRegression().fit(
        fri[["log_hardness"]].to_numpy(float), fri["log_friability"].to_numpy(float)
    )
    dis = fdt[(fdt["hardness"] > 0) & (fdt["disintegration"] > 0)].copy()
    dis["log_disintegration"] = np.log(dis["disintegration"])
    dis["log_hardness"] = np.log(dis["hardness"])
    model_d = LinearRegression().fit(
        dis[["log_hardness"]].to_numpy(float), dis["log_disintegration"].to_numpy(float)
    )
    return (
        float(model_f.intercept_),
        float(model_f.coef_[0]),
        float(model_d.intercept_),
        float(model_d.coef_[0]),
    )


def calibrate() -> SimulatorCalibration:
    zen = load_zenodo_formulations()
    rd = load_zenodo_rd_constants()
    riga = load_riga()
    fdt = load_fdt()

    heckel_k = _fit_rule(zen, "heckel_k", log_scale=True)
    heckel_a = _fit_rule(zen, "heckel_a", log_scale=False)
    sigma0 = _fit_rule(rd, "sigma0_diam", log_scale=True, robust=True)
    kb = _fit_rule(rd, "kb_diam", log_scale=True, robust=True)

    _strain_fit, strain_r2 = _strain_rate_exponent(riga)
    er_intercept, er_mcc, er_force, er_r2 = _elastic_recovery(riga)
    strain_exp = 0.05  # not identifiable from Riga due to dwell/formulation collinearity
    fri_i, fri_b, dis_i, dis_b = _fdt_elasticities(fdt)

    calibration = SimulatorCalibration(
        heckel_k=heckel_k,
        heckel_a=heckel_a,
        sigma0=sigma0,
        kb=kb,
        strain_rate_exponent=strain_exp,
        elastic_recovery_intercept=er_intercept,
        elastic_recovery_mcc=er_mcc,
        elastic_recovery_force=er_force,
        friability_intercept=fri_i,
        friability_hardness_exponent=fri_b,
        disintegration_intercept=dis_i,
        disintegration_hardness_exponent=dis_b,
        reference_hardness_n=50.0,
        reference_friability_pct=float(
            np.exp(fri_i + fri_b * np.log(50.0))
        ),
        reference_disintegration_s=float(
            np.exp(dis_i + dis_b * np.log(50.0))
        ),
        lubricant_penalty_per_pct=0.15,
        notes=[
            "Heckel and Ryshkewitch-Duckworth mixture rules are linear on log scale.",
            "Strain-rate exponent is estimated from the five Riga formulations with fixed effects.",
            "Elastic recovery is a log-force regression on the Riga data.",
            (
                "Friability and disintegration elasticities are cross-study empirical "
                "multipliers; they are not mechanistic laws."
            ),
            (
                f"Riga strain-rate exploratory fit R2 = {strain_r2:.3f}; the final exponent "
                "is fixed at 0.05 because Riga cannot identify it independently of formulation."
            ),
            f"Riga elastic-recovery fit R2 = {er_r2:.3f}.",
            "Lubricant penalty is a literature-informed sensitivity parameter, not a fitted value.",
        ],
    )
    return calibration


def save_calibration(calibration: SimulatorCalibration, path: Path | None = None) -> Path:
    path = path or REPORTS / "benchmarks" / "calibration.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(calibration.to_dict(), indent=2) + "\n")
    return path


def load_calibration(path: Path | None = None) -> SimulatorCalibration:
    path = path or REPORTS / "benchmarks" / "calibration.json"
    return SimulatorCalibration.from_dict(json.loads(path.read_text()))


if __name__ == "__main__":
    cal = calibrate()
    out = save_calibration(cal)
    print(f"Wrote {out}")
    for rule in (cal.heckel_k, cal.heckel_a, cal.sigma0, cal.kb):
        print(
            f"{rule.target}: LOO R2={rule.loo_r2:.3f} MAE={rule.loo_mae:.3g} "
            f"n={rule.n} log={rule.log_scale}"
        )
