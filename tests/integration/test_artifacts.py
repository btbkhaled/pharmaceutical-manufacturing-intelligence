from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"
APP = ROOT / "dashboard" / "src" / "data"


def test_processed_counts() -> None:
    if not (DATA / "fdt_clean.parquet").exists():
        pytest.skip("processed data are generated locally and gitignored")
    assert len(pd.read_parquet(DATA / "fdt_clean.parquet")) == 1982
    assert len(pd.read_parquet(DATA / "lek_clean.parquet")) == 1005
    assert len(pd.read_parquet(DATA / "riga_clean.parquet")) == 25
    assert len(pd.read_parquet(DATA / "zenodo_formulations.parquet")) == 13
    assert len(pd.read_parquet(DATA / "zenodo_rd_constants.parquet")) == 12


def test_dashboard_json() -> None:
    for name in ["overview.json", "datasets.json", "simulator.json", "lek.json", "fdt.json",
                 "optimization.json", "oos.json"]:
        payload = json.loads((APP / name).read_text())
        assert payload


def test_metrics_are_present() -> None:
    fdt = json.loads((ROOT / "reports" / "benchmarks" / "fdt_metrics.json").read_text())
    lek = json.loads((ROOT / "reports" / "benchmarks" / "lek_metrics.json").read_text())
    assert "hardness" in fdt["metrics"]
    assert "tbl_tensile" in lek["metrics"]
    assert fdt["n_rows"] == 1982
    assert lek["n_rows"] == 1005
