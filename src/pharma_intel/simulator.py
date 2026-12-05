"""Reduced-order mechanistic simulator for direct-compression tablets.

The simulator is deliberately small and inspectable:

* Heckel densification;
* Ryshkewitch-Duckworth tensile strength;
* Fell-Newton diametral hardness;
* empirical friability / disintegration multipliers;
* a Weibull-style dissolution illustration;
* a USP <905>-style acceptance value from a Monte Carlo weight sample;
* a heuristic capping/lamination risk index.

It is a research and teaching tool.  It is not a finite-element model, not a
DEM simulation, and not a GMP-validated predictive system.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

import numpy as np

from pharma_intel.calibration import SimulatorCalibration, load_calibration

# Material properties used for first-order mixing.  Values are literature
# anchors or pure-material values from the Zenodo dataset.  API and lactose
# parameters are deliberately conservative priors, not fitted values.
MATERIALS: dict[str, dict[str, float]] = {
    "mcc": {
        "true_density": 1.6374,
        "heckel_k": 0.005565,
        "heckel_a": 0.9830,
        "sigma0": 21.7,
        "kb": 6.6,
        "solubility_mg_ml": 0.0,
    },
    "dcpd": {
        "true_density": 2.4380,
        "heckel_k": 0.001996,
        "heckel_a": 1.2533,
        "sigma0": 20.5,
        "kb": 15.0,
        "solubility_mg_ml": 0.0,
    },
    "pgs": {
        "true_density": 1.6610,
        "heckel_k": 0.003164,
        "heckel_a": 1.0358,
        "sigma0": 23.8,
        "kb": 10.8,
        "solubility_mg_ml": 0.0,
    },
    "lactose": {
        "true_density": 1.5200,
        "heckel_k": 0.002500,
        "heckel_a": 1.0500,
        "sigma0": 15.0,
        "kb": 9.0,
        "solubility_mg_ml": 200.0,
    },
    "api_paracetamol": {
        "true_density": 1.2930,
        "heckel_k": 0.001500,
        "heckel_a": 0.9500,
        "sigma0": 8.0,
        "kb": 12.0,
        "solubility_mg_ml": 14.0,
    },
    "ccs": {
        "true_density": 1.6000,
        "heckel_k": 0.003000,
        "heckel_a": 1.0000,
        "sigma0": 12.0,
        "kb": 10.0,
        "solubility_mg_ml": 0.0,
    },
    "mgst": {
        "true_density": 1.0900,
        "heckel_k": 0.001000,
        "heckel_a": 1.1000,
        "sigma0": 5.0,
        "kb": 15.0,
        "solubility_mg_ml": 0.0,
    },
    "silica": {
        "true_density": 2.2000,
        "heckel_k": 0.000500,
        "heckel_a": 1.2000,
        "sigma0": 3.0,
        "kb": 18.0,
        "solubility_mg_ml": 0.0,
    },
}

MATERIAL_KEYS = ["mcc", "dcpd", "pgs", "lactose", "api_paracetamol", "ccs", "mgst", "silica"]


@dataclass
class Formulation:
    """Mass fractions of a direct-compression formulation."""

    api_fraction: float = 0.25
    mcc_fraction: float = 0.40
    lactose_fraction: float = 0.30
    dcpd_fraction: float = 0.0
    pgs_fraction: float = 0.0
    ccs_fraction: float = 0.03
    mgst_fraction: float = 0.01
    silica_fraction: float = 0.005
    api_name: str = "paracetamol"
    api_solubility_mg_ml: float = 14.0
    api_true_density: float = 1.293

    def __post_init__(self) -> None:
        values = [
            self.api_fraction,
            self.mcc_fraction,
            self.lactose_fraction,
            self.dcpd_fraction,
            self.pgs_fraction,
            self.ccs_fraction,
            self.mgst_fraction,
            self.silica_fraction,
        ]
        if min(values) < 0:
            raise ValueError("Formulation fractions must be non-negative.")
        total = sum(values)
        if total <= 0:
            raise ValueError("Formulation fractions must sum to a positive value.")
        if abs(total - 1.0) > 1e-6:
            for name in self.__dataclass_fields__:
                if name.endswith("_fraction"):
                    setattr(self, name, getattr(self, name) / total)

    def as_materials(self) -> dict[str, float]:
        return {
            "api_paracetamol": self.api_fraction,
            "mcc": self.mcc_fraction,
            "lactose": self.lactose_fraction,
            "dcpd": self.dcpd_fraction,
            "pgs": self.pgs_fraction,
            "ccs": self.ccs_fraction,
            "mgst": self.mgst_fraction,
            "silica": self.silica_fraction,
        }

    def composition(self) -> dict[str, float]:
        return {
            "mcc_fraction": self.mcc_fraction,
            "dcpd_fraction": self.dcpd_fraction,
            "pgs_fraction": self.pgs_fraction,
        }

    def normalized_excipient_composition(self) -> dict[str, float]:
        total = self.mcc_fraction + self.dcpd_fraction + self.pgs_fraction
        if total <= 0:
            return {"mcc_fraction": 1.0, "dcpd_fraction": 0.0, "pgs_fraction": 0.0}
        return {
            "mcc_fraction": self.mcc_fraction / total,
            "dcpd_fraction": self.dcpd_fraction / total,
            "pgs_fraction": self.pgs_fraction / total,
        }

    def to_dict(self) -> dict[str, float | str]:
        return asdict(self)


@dataclass
class ProcessConditions:
    """Direct-compression process settings."""

    force_kn: float = 15.0
    precompression_kn: float = 3.0
    speed_rpm: float = 40.0
    dwell_ms: float = 40.0
    punch_diameter_mm: float = 9.0
    tablet_weight_mg: float = 300.0
    fill_depth_mm: float = 8.0

    def __post_init__(self) -> None:
        if self.force_kn <= 0 or self.punch_diameter_mm <= 0 or self.tablet_weight_mg <= 0:
            raise ValueError("Force, punch diameter and tablet weight must be positive.")
        if self.dwell_ms <= 0:
            raise ValueError("Dwell time must be positive.")


@dataclass
class SimulationResult:
    """Predicted tablet quality attributes and mechanistic intermediates."""

    porosity: float
    relative_density: float
    tensile_strength_mpa: float
    hardness_n: float
    thickness_mm: float
    friability_pct: float
    disintegration_s: float
    dissolution_q30_pct: float
    weight_rsd_pct: float
    acceptance_value: float
    capping_risk: float
    true_density_g_cm3: float
    compaction_pressure_mpa: float
    elastic_recovery_pct: float
    strain_rate_factor: float
    lubricant_factor: float
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _weighted(materials: dict[str, float], key: str) -> float:
    return float(sum(MATERIALS[m][key] * w for m, w in materials.items() if w > 0))


def formulation_true_density(formulation: Formulation) -> float:
    materials = formulation.as_materials()
    inverse = sum(w / MATERIALS[m]["true_density"] for m, w in materials.items() if w > 0)
    return 1.0 / inverse


def mcs_class(formulation: Formulation, result: SimulationResult | None = None) -> str:
    """A coarse, transparent Manufacturing Classification System screen.

    This is an educational heuristic, not the full MCS decision tree.
    """
    api_load = formulation.api_fraction
    if result is None:
        return "unclassified"
    if api_load >= 0.40 or result.tensile_strength_mpa < 1.0:
        return "C — poor compactability / granulation likely"
    if result.friability_pct > 1.0 or result.capping_risk > 0.5:
        return "B — direct compression risky"
    return "A — direct compression plausible"


def simulate(
    formulation: Formulation,
    process: ProcessConditions,
    calibration: SimulatorCalibration | None = None,
    *,
    seed: int = 20261205,
) -> SimulationResult:
    """Run the reduced-order simulator for one formulation/process point."""
    calibration = calibration or load_calibration()
    materials = formulation.as_materials()
    rho_true = formulation_true_density(formulation)
    area_mm2 = math.pi * (process.punch_diameter_mm / 2) ** 2
    pressure_mpa = process.force_kn * 1000.0 / area_mm2

    # First-order material mixing.  The Zenodo mixture rules are used for the
    # MCC/DCPD/PGS subspace; API/lactose/CCS/MgSt/silica are handled with
    # conservative material anchors instead of pretending to have calibrated
    # parameters for them.
    k = _weighted(materials, "heckel_k")
    a = _weighted(materials, "heckel_a")

    # Blend-level Heckel parameters for the excipient subspace (diagnostic).
    comp = formulation.normalized_excipient_composition()
    k_blend = calibration.heckel_k.predict(comp)
    a_blend = calibration.heckel_a.predict(comp)
    excipient_fraction = max(1e-9, 1.0 - formulation.api_fraction - formulation.lactose_fraction)
    if excipient_fraction > 0.05:
        k = excipient_fraction * k_blend + (1 - excipient_fraction) * k
        a = excipient_fraction * a_blend + (1 - excipient_fraction) * a

    densification = k * pressure_mpa + a
    relative_density_in_die = 1.0 - math.exp(-max(-50.0, min(50.0, densification)))
    relative_density_in_die = float(np.clip(relative_density_in_die, 0.05, 0.999))

    er_pct = (
        calibration.elastic_recovery_intercept
        + calibration.elastic_recovery_mcc * formulation.mcc_fraction
        + calibration.elastic_recovery_force * process.force_kn
    )
    er_pct = float(np.clip(er_pct, 0.5, 20.0))
    relative_density = relative_density_in_die / (1.0 + er_pct / 100.0)
    relative_density = float(np.clip(relative_density, 0.05, 0.995))
    porosity = 1.0 - relative_density

    sigma0 = _weighted(materials, "sigma0")
    kb = _weighted(materials, "kb")
    # Use the calibrated excipient-subspace rules when the formulation is a
    # plain MCC/DCPD/PGS blend; otherwise keep material-anchored values.
    if formulation.api_fraction + formulation.lactose_fraction < 0.01:
        sigma0 = calibration.sigma0.predict(comp)
        kb = calibration.kb.predict(comp)

    lubricant_factor = math.exp(-calibration.lubricant_penalty_per_pct * formulation.mgst_fraction * 100.0)
    strain_factor = (process.dwell_ms / 50.0) ** calibration.strain_rate_exponent
    tensile = sigma0 * math.exp(-kb * porosity) * lubricant_factor * strain_factor
    tensile = float(max(0.01, tensile))

    thickness_mm = process.tablet_weight_mg / (rho_true * relative_density * area_mm2)
    thickness_mm = float(np.clip(thickness_mm, 0.5, 20.0))
    hardness_n = tensile * math.pi * process.punch_diameter_mm * thickness_mm / 2.0

    # Empirical shape multipliers calibrated on FDT.  They are clipped to a
    # plausible range and are explicitly cross-study approximations.
    friability = math.exp(
        calibration.friability_intercept
        + calibration.friability_hardness_exponent * math.log(max(hardness_n, 1.0))
    )
    friability = float(np.clip(friability, 0.0, 20.0))

    disintegration = math.exp(
        calibration.disintegration_intercept
        + calibration.disintegration_hardness_exponent * math.log(max(hardness_n, 1.0))
    )
    disintegration *= (1.0 + 0.8 * formulation.mgst_fraction * 100.0) / (
        1.0 + 8.0 * formulation.ccs_fraction
    )
    disintegration = float(np.clip(disintegration, 1.0, 1800.0))

    # Illustrative immediate-release Weibull-style Q30.  This is not a
    # validated dissolution model; the dashboard labels it as illustrative.
    dissolution_k = (
        0.02
        + 0.60 * porosity
        + 1.5 * formulation.ccs_fraction
        - 0.10 * formulation.mgst_fraction * 100.0
        + 0.002 * formulation.api_solubility_mg_ml
    )
    dissolution_k = float(np.clip(dissolution_k, 0.02, 5.0))
    q30 = 100.0 * (1.0 - math.exp(-dissolution_k * 30.0**0.8))
    q30 = float(np.clip(q30, 0.0, 100.0))

    weight_rsd = 0.45 + 1.6 * (process.speed_rpm / 80.0) + 0.6 * max(0.0, 0.95 - relative_density)
    weight_rsd = float(np.clip(weight_rsd, 0.2, 8.0))

    # USP <905>-style acceptance value from a 10-tablet Monte Carlo sample.
    rng = np.random.default_rng(seed)
    masses = rng.normal(
        process.tablet_weight_mg,
        process.tablet_weight_mg * weight_rsd / 100.0,
        10,
    )
    mean_pct = 100.0 * float(np.mean(masses)) / process.tablet_weight_mg
    s_pct = 100.0 * float(np.std(masses, ddof=1)) / process.tablet_weight_mg
    m = mean_pct if 98.5 <= mean_pct <= 101.5 else (98.5 if mean_pct < 98.5 else 101.5)
    acceptance_value = abs(m - mean_pct) + 2.4 * s_pct
    acceptance_value = float(np.clip(acceptance_value, 0.0, 50.0))

    capping = max(0.0, (er_pct - 12.0) / 8.0) + max(0.0, (porosity - 0.22) / 0.10)
    capping_risk = float(np.clip(capping, 0.0, 1.0))

    return SimulationResult(
        porosity=porosity,
        relative_density=relative_density,
        tensile_strength_mpa=tensile,
        hardness_n=float(hardness_n),
        thickness_mm=thickness_mm,
        friability_pct=friability,
        disintegration_s=disintegration,
        dissolution_q30_pct=q30,
        weight_rsd_pct=weight_rsd,
        acceptance_value=acceptance_value,
        capping_risk=capping_risk,
        true_density_g_cm3=rho_true,
        compaction_pressure_mpa=pressure_mpa,
        elastic_recovery_pct=er_pct,
        strain_rate_factor=strain_factor,
        lubricant_factor=lubricant_factor,
        notes=[
            "Reduced-order mechanistic simulator; not a DEM/FEM model.",
            "API and lactose parameters are conservative literature anchors, not fitted values.",
            "Dissolution Q30 is illustrative and not a validated profile.",
        ],
    )


def simulate_monte_carlo(
    formulation: Formulation,
    process: ProcessConditions,
    *,
    n: int = 200,
    force_cv: float = 0.05,
    speed_cv: float = 0.10,
    dwell_cv: float = 0.10,
    mgst_sd: float = 0.002,
    seed: int = 20261205,
    calibration: SimulatorCalibration | None = None,
) -> dict[str, dict[str, float]]:
    """Propagate process and lubricant variability through the simulator."""
    calibration = calibration or load_calibration()
    rng = np.random.default_rng(seed)
    records: list[dict[str, float]] = []
    for i in range(n):
        force = max(0.1, process.force_kn * (1.0 + rng.normal(0, force_cv)))
        speed = max(1.0, process.speed_rpm * (1.0 + rng.normal(0, speed_cv)))
        dwell = max(1.0, process.dwell_ms * (1.0 + rng.normal(0, dwell_cv)))
        mgst = float(np.clip(formulation.mgst_fraction + rng.normal(0, mgst_sd), 0.0, 0.05))
        f = Formulation(**{**formulation.to_dict(), "mgst_fraction": mgst})
        p = ProcessConditions(
            force_kn=force,
            precompression_kn=process.precompression_kn,
            speed_rpm=speed,
            dwell_ms=dwell,
            punch_diameter_mm=process.punch_diameter_mm,
            tablet_weight_mg=process.tablet_weight_mg,
            fill_depth_mm=process.fill_depth_mm,
        )
        result = simulate(f, p, calibration=calibration, seed=seed + i)
        records.append(
            {
                "hardness_n": result.hardness_n,
                "tensile_strength_mpa": result.tensile_strength_mpa,
                "friability_pct": result.friability_pct,
                "disintegration_s": result.disintegration_s,
                "dissolution_q30_pct": result.dissolution_q30_pct,
                "weight_rsd_pct": result.weight_rsd_pct,
                "acceptance_value": result.acceptance_value,
                "capping_risk": result.capping_risk,
            }
        )
    out: dict[str, dict[str, float]] = {}
    for key in records[0]:
        values = np.array([r[key] for r in records], dtype=float)
        out[key] = {
            "mean": float(np.mean(values)),
            "std": float(np.std(values, ddof=1)),
            "p05": float(np.quantile(values, 0.05)),
            "p50": float(np.quantile(values, 0.50)),
            "p95": float(np.quantile(values, 0.95)),
        }
    return out


def default_virtual_formulation() -> Formulation:
    """The illustrative 25% paracetamol immediate-release tablet."""
    return Formulation(
        api_fraction=0.25,
        mcc_fraction=0.405,
        lactose_fraction=0.30,
        dcpd_fraction=0.0,
        pgs_fraction=0.0,
        ccs_fraction=0.03,
        mgst_fraction=0.01,
        silica_fraction=0.005,
        api_name="paracetamol",
        api_solubility_mg_ml=14.0,
        api_true_density=1.293,
    )


def default_process() -> ProcessConditions:
    return ProcessConditions(
        force_kn=12.0,
        precompression_kn=3.0,
        speed_rpm=40.0,
        dwell_ms=40.0,
        punch_diameter_mm=9.0,
        tablet_weight_mg=300.0,
        fill_depth_mm=8.0,
    )


if __name__ == "__main__":
    cal = load_calibration()
    f = default_virtual_formulation()
    p = default_process()
    result = simulate(f, p, cal)
    print(result.to_dict())
    print("MCS:", mcs_class(f, result))
