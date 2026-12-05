from __future__ import annotations

import numpy as np
import pytest

from pharma_intel.data import numeric, snake_case, validate_no_leakage
from pharma_intel.models import _metrics


def test_perfect_prediction_metrics() -> None:
    y = np.array([1.0, 2.0, 3.0, 4.0])
    m = _metrics(y, y)
    assert m["mae"] == pytest.approx(0.0)
    assert m["r2"] == pytest.approx(1.0)
    assert m["n"] == 4


def test_metrics_ignore_nan() -> None:
    m = _metrics(np.array([1.0, np.nan, 3.0]), np.array([1.0, 2.0, 3.0]))
    assert m["n"] == 2


def test_snake_case() -> None:
    assert snake_case("Dwell time 90% of force (ms)") == "dwell_time_90_pct_of_force_ms"
    assert snake_case("HARDNESS") == "hardness"


def test_numeric_comma() -> None:
    import pandas as pd

    out = numeric(pd.Series(["1,5", "2.5", "bad"]))
    assert out.iloc[0] == 1.5
    assert out.iloc[1] == 2.5
    assert np.isnan(out.iloc[2])


def test_leakage_guard() -> None:
    with pytest.raises(ValueError):
        validate_no_leakage(["a", "b"], ["b", "c"])
