from __future__ import annotations

import pytest

from pharma_intel.calibration import load_calibration
from pharma_intel.simulator import (
    Formulation,
    ProcessConditions,
    default_process,
    default_virtual_formulation,
    formulation_true_density,
    mcs_class,
    simulate,
    simulate_monte_carlo,
)


@pytest.fixture(scope="module")
def calibration():
    return load_calibration()


def test_default_formulation_sums_to_one() -> None:
    f = default_virtual_formulation()
    total = sum(
        getattr(f, name)
        for name in f.__dataclass_fields__
        if name.endswith("_fraction")
    )
    assert total == pytest.approx(1.0, abs=1e-9)


def test_true_density_is_plausible() -> None:
    rho = formulation_true_density(default_virtual_formulation())
    assert 1.2 < rho < 2.0


def test_simulation_outputs_are_bounded(calibration) -> None:
    result = simulate(default_virtual_formulation(), default_process(), calibration)
    assert 0.0 < result.porosity < 1.0
    assert result.tensile_strength_mpa > 0
    assert result.hardness_n > 0
    assert 0 <= result.friability_pct <= 20
    assert 1 <= result.disintegration_s <= 1800
    assert 0 <= result.dissolution_q30_pct <= 100
    assert 0 <= result.capping_risk <= 1


def test_hardness_increases_with_force(calibration) -> None:
    f = default_virtual_formulation()
    p = default_process()
    low = simulate(f, ProcessConditions(**{**p.__dict__, "force_kn": 8.0}), calibration)
    high = simulate(f, ProcessConditions(**{**p.__dict__, "force_kn": 20.0}), calibration)
    assert high.hardness_n > low.hardness_n


def test_formulation_normalises() -> None:
    f = Formulation(api_fraction=0.25, mcc_fraction=0.25, lactose_fraction=0.25,
                    ccs_fraction=0.03, mgst_fraction=0.01, silica_fraction=0.005)
    total = sum(
        getattr(f, name)
        for name in f.__dataclass_fields__
        if name.endswith("_fraction")
    )
    assert total == pytest.approx(1.0, abs=1e-9)


def test_monte_carlo_keys(calibration) -> None:
    mc = simulate_monte_carlo(
        default_virtual_formulation(), default_process(), n=20, calibration=calibration
    )
    assert "hardness_n" in mc
    assert mc["hardness_n"]["p05"] <= mc["hardness_n"]["p95"]


def test_mcs_class_is_a_string(calibration) -> None:
    f = default_virtual_formulation()
    r = simulate(f, default_process(), calibration)
    assert isinstance(mcs_class(f, r), str)
