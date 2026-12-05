from __future__ import annotations

import sys
from pathlib import Path

for _parent in Path(__file__).resolve().parents:
    if (_parent / "bootstrap.py").exists():
        sys.path.insert(0, str(_parent))
        break
import streamlit as st

import bootstrap  # noqa: F401
from components.data import load
from components.style import inject_css
from components.ui import callout, footer, hero, section

st.set_page_config(page_title="Data provenance · Pharma Intelligence", page_icon="🗂️", layout="wide")
inject_css()

data = load("datasets.json")
overview = load("overview.json")
datasets = data.get("datasets", [])

hero(
    "Data provenance",
    "What is real, what is literature, what is simulated.",
    "The platform uses five public sources. Raw production and experimental archives stay outside "
    "the public repository; the app contains only derived aggregates. Every dataset has a licence, "
    "a role and a redistribution rule.",
    badges=[("Real production", "real"), ("Real experiments", "real"), ("Literature", "lit"),
            ("Benchmark", "bench"), ("Simulated", "sim")],
)

section(
    "The five sources",
    "Small data, deliberately chosen",
    "The 16.9 GB Zenodo archive was not downloaded wholesale. We kept the preprocessed "
    "density-pressure tables, the published Ryshkewitch–Duckworth constants and the raw pure-material "
    "curves needed for the mechanistic audit.",
)
for ds in datasets:
    kind = {
        "real_production": "real",
        "real_experimental": "real",
        "literature_curated": "lit",
        "published_benchmark": "bench",
    }.get(ds["source_type"], "neutral")
    with st.expander(f"{ds['name']}  ·  {ds['source_type']}", expanded=False):
        c1, c2, c3 = st.columns(3)
        c1.metric("Rows / scope", ds["rows"])
        c2.metric("Licence", ds["license"].split(";")[0])
        c3.metric("Redistribution", ds["redistribution"])
        st.markdown(f"**Use:** {ds['use']}")
        st.markdown(f"**Licence detail:** {ds['license']}")
        st.markdown(f"**Provenance badge:** `{kind}`")

st.markdown("---")
section(
    "Budget and governance",
    "1.47 GB downloaded · 1.9 GB hard cap",
    "The public app contains no raw Lek, Zenodo or Riga files. The download script enforces the cap "
    "and the CI budget check rejects accidental data bloat.",
)
b1, b2, b3, b4 = st.columns(4)
b1.metric("Core download", f"{data.get('budget', {}).get('core_download_gb', 1.47):.2f} GB")
b2.metric("Hard cap", f"{data.get('budget', {}).get('download_cap_gb', 1.9):.1f} GB")
b3.metric("Raw data in public app", "None")
b4.metric("Zenodo full archive", "Refused")

st.markdown(
    """
    **Separation rules**
    - `real_production` — released batches from Lek; used only for process-to-quality models.
    - `real_experimental` — Zenodo and Riga compaction experiments; used for mechanistic calibration and external validation.
    - `literature_curated` — 1,982 FDT formulations; used for formulation-only models, with group CV by API.
    - `published_benchmark` — independent Nat. Commun. source data; never used for training.
    - `simulated` — virtual tablet, optimisation and OOS scenarios; badge visible in every chart.
    """
)

st.markdown("---")
section(
    "Why not 16 GB?",
    "The volume was not the value.",
    "The full Zenodo record is dominated by raw force-displacement curves, X-ray tomography and "
    "optical microscopy. The preprocessed density-pressure tables and published RD constants already "
    "support the mechanistic calibration. The 1.3 GB raw pure-material archive is kept only for a "
    "raw audit and independent Heckel check; raw blends and crushing archives were deliberately excluded.",
)
callout(
    "Data are used under their original licences. The Lek Figshare record has no explicit dataset "
    "licence; only derived aggregates and model outputs are published. FDT is CC0. Zenodo and Riga "
    "are CC BY 4.0. The Nat. Commun. source data are CC BY 4.0; its full repository is CC BY-NC and "
    "is not redistributed."
)
footer()
