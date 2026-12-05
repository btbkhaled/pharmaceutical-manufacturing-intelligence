"""Project paths and shared constants."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
DATA_MANIFESTS = ROOT / "data" / "manifests"
DASHBOARD_DATA = ROOT / "dashboard" / "src" / "data"
REPORTS = ROOT / "reports"
REPORT_FIGURES = REPORTS / "figures"
DOCS = ROOT / "docs"

SEED = 20261205
DATA_BUDGET_GB = 1.9

# Standard research-use-only wording used across the project.
DISCLAIMER = (
    "Research use only. This platform is not a GMP-validated system and must "
    "not be used for regulatory submissions, batch release, or clinical decisions."
)

# Direct-compression quality target product profile for the virtual case study.
# These are illustrative in-silico specifications, not a regulatory specification.
QTPP = {
    "tablet_weight_mg": 300.0,
    "diameter_mm": 9.0,
    "api_fraction": 0.25,
    "hardness_min_n": 50.0,
    "hardness_max_n": 100.0,
    "friability_max_pct": 1.0,
    "disintegration_max_s": 900.0,
    "dissolution_q30_min_pct": 80.0,
    "weight_rsd_max_pct": 2.0,
    "acceptance_value_max": 15.0,
}

# Columns that are identifiers / dates / targets, never model features.
LEK_ID_COLUMNS = {
    "batch",
    "start",
    "date",
    "code",
    "strength",
    "api_code",
    "api_batch",
    "smcc_batch",
    "lactose_batch",
    "starch_batch",
}

LEK_TARGETS = {
    "tbl_tensile": "Tablet tensile strength (MPa)",
    "tbl_av_hardness": "Tablet hardness (N)",
    "dissolution_av": "Drug release average (%)",
    "dissolution_min": "Drug release minimum (%)",
    "tbl_rsd_weight": "Tablet weight RSD (%)",
    "impurities_total": "Total impurities (%)",
}

FDT_TARGETS = {
    "hardness": "Reported tablet hardness",
    "friability": "Friability (%)",
    "disintegration": "Disintegration time (s)",
}
