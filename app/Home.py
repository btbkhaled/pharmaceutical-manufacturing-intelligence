from __future__ import annotations

import sys
from pathlib import Path

for _parent in Path(__file__).resolve().parents:
    if (_parent / "bootstrap.py").exists():
        sys.path.insert(0, str(_parent))
        break
import streamlit as st

import bootstrap  # noqa: F401
from components.charts import radar
from components.data import load
from components.style import inject_css
from components.ui import callout, finding, footer, hero, kpi_row, metric_card, section

st.set_page_config(
    page_title="Pharmaceutical Manufacturing Intelligence",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()

overview = load("overview.json")
headline = overview.get("headline", {})
results = overview.get("key_results", {})
virtual = overview.get("default_virtual_tablet", {})
pred = virtual.get("prediction", {})

hero(
    "Signature Project 03 · Pharmaceutical Manufacturing",
    "From powder to tablet.<br>A calibrated compression digital twin.",
    "Predicting tablet quality from formulation and direct-compression process parameters — "
    "with real production batches, public experimental data, explicit uncertainty and an "
    "honest separation between what is measured, what is modelled and what is simulated.",
    badges=[
        ("1,005 real batches", "real"),
        ("1,982 formulations", "lit"),
        ("19 experimental formulations", "real"),
        ("1.47 GB data budget", "bench"),
        ("Research use only", "sim"),
    ],
)

kpi_row(
    [
        ("Production reality", f"{headline.get('lek_batches', 0):,}", "Lek batches · 2018–2021"),
        ("Literature formulations", f"{headline.get('fdt_formulations', 0):,}", "FDT · 124 APIs"),
        ("Mechanistic calibration", f"{headline.get('zenodo_formulations', 0) + headline.get('riga_formulations', 0)}", "13 Zenodo + 5 Riga formulations"),
        ("Downloaded data", "1.47 GB", "hard cap 1.9 GB · raw gitignored"),
    ]
)

st.markdown("<br>", unsafe_allow_html=True)
section(
    "The scientific question",
    "Can we predict tablet quality before compression — and know when the prediction is trustworthy?",
    "The platform links formulation properties, compression-process settings and five critical quality "
    "attributes in one inspectable chain. It does not claim GMP validation. It does show where the "
    "evidence is strong, where it is weak, and where the model is extrapolating.",
)

col1, col2, col3 = st.columns(3)
with col1:
    metric_card(
        "Process → tensile strength",
        f"R² {results.get('lek_tensile_r2', 0):.2f}",
        "Forward-in-time holdout on 302 production batches · XGBoost",
    )
with col2:
    metric_card(
        "Mechanistic density transfer",
        f"R² {results.get('zenodo_density_r2', 0):.2f}",
        "Leave-one-formulation-out on 13 Zenodo systems",
    )
with col3:
    metric_card(
        "External rank transfer",
        f"ρ {results.get('riga_tensile_spearman', 0):.2f}",
        "Riga MCC/CaHPO4 tensile ranking · absolute scale does not transfer",
    )

st.markdown("<br>", unsafe_allow_html=True)
section(
    "What the evidence actually says",
    "Three positive findings, two negative findings, no cherry-picking.",
    "The negative results are part of the product. They define the applicability domain and the "
    "experiments that would be needed next.",
)
c1, c2 = st.columns(2)
with c1:
    finding(
        "<b>Working:</b> compression-process signals predict tablet tensile strength on a future "
        "production period (R² 0.76), far above the mean baseline."
    )
    finding(
        "<b>Working:</b> the mechanistic simulator captures relative-density trends across unseen "
        "excipient formulations (LOFO R² 0.80, Spearman 0.95)."
    )
    finding(
        "<b>Working:</b> formulation descriptors carry a modest signal for disintegration time "
        "(R² 0.18) and weight RSD (R² 0.11), enough for screening but not for release."
    )
with c2:
    finding(
        "<b>Negative:</b> literature-curated formulation descriptors do <i>not</i> beat the mean "
        "baseline for reported hardness or friability across unseen APIs. Cross-study units and "
        "methods dominate the signal.",
        "neg",
    )
    finding(
        "<b>Negative:</b> absolute mechanistic transfer to the Riga MCC/CaHPO4 system fails "
        "(tensile MAE 5.9 MPa) even though ranking transfers (ρ 0.87). Equipment and material "
        "differences cannot be ignored.",
        "neg",
    )
    finding(
        "<b>Consequence:</b> the virtual tablet is an exploratory in-silico scenario, not a "
        "validated product. Optimisation recommendations require experimental confirmation.",
        "warn",
    )

st.markdown("<br>", unsafe_allow_html=True)
section(
    "Evidence pyramid",
    "Real production → real experiments → literature → simulation",
    "Every table and chart carries a provenance badge. The public app never mixes a simulated "
    "point into a real-data metric.",
)
p1, p2, p3, p4 = st.columns(4)
with p1:
    metric_card("Tier 3 · Production", "1,005", "Real batches · process → CQA")
with p2:
    metric_card("Tier 1 · Experiments", "18", "13 Zenodo + 5 Riga formulations")
with p3:
    metric_card("Tier 2 · Literature", "1,982", "124 APIs · formulation → CQA")
with p4:
    metric_card("Application", "Virtual", "25% paracetamol · 300 mg · 9 mm")

st.markdown("<br>", unsafe_allow_html=True)
left, right = st.columns([1.15, 1])
with left:
    section(
        "Default virtual tablet",
        "25% paracetamol immediate-release tablet",
        "A transparent scenario used to demonstrate optimisation and OOS reasoning. It is not an "
        "experimental formulation and has not been manufactured.",
    )
    kpi_row(
        [
            ("Hardness", f"{pred.get('hardness_n', 0):.0f} N", "target 50–100 N"),
            ("Friability", f"{pred.get('friability_pct', 0):.2f} %", "target ≤ 1.0%"),
            ("Q30", f"{pred.get('dissolution_q30_pct', 0):.0f} %", "target ≥ 80%"),
        ]
    )
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='small-note'>MCS screen: <b>{virtual.get('mcs_class', 'unclassified')}</b>. "
        "The MCS label is an educational heuristic, not a regulatory classification.</div>",
        unsafe_allow_html=True,
    )
with right:
    labels = ["Hardness", "Low friability", "Fast DT", "Q30", "Low capping"]
    values = [
        min(100.0, pred.get("hardness_n", 0)),
        max(0.0, 100.0 - pred.get("friability_pct", 0) * 100),
        max(0.0, 100.0 - pred.get("disintegration_s", 0) / 9.0),
        pred.get("dissolution_q30_pct", 0),
        max(0.0, 100.0 - pred.get("capping_risk", 0) * 100),
    ]
    st.plotly_chart(radar(labels, values, title="Predicted quality profile (normalised)"),
                    use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)
section(
    "Explore the platform",
    "Nine pages, one chain of evidence",
    "Start with provenance, move to the simulator, then test the models and the optimisation.",
)
st.markdown(
    """
    <div class="pipeline">
      <div class="pipeline-step"><div class="n">01</div><div class="t">Data provenance</div><div class="d">What is real, literature, benchmark or simulated.</div></div>
      <div class="pipeline-step"><div class="n">02</div><div class="t">Formulation explorer</div><div class="d">Change composition and see predicted CQAs.</div></div>
      <div class="pipeline-step"><div class="n">03</div><div class="t">Compression simulator</div><div class="d">Mechanistic curves, force sweeps, uncertainty.</div></div>
      <div class="pipeline-step"><div class="n">04</div><div class="t">Quality prediction</div><div class="d">Real-data models and honest baselines.</div></div>
      <div class="pipeline-step"><div class="n">05</div><div class="t">Explainability</div><div class="d">SHAP, sensitivity, mechanistic checks.</div></div>
      <div class="pipeline-step"><div class="n">06</div><div class="t">Optimisation</div><div class="d">Pareto trade-offs and robust candidates.</div></div>
      <div class="pipeline-step"><div class="n">07</div><div class="t">OOS & risk</div><div class="d">Failure scenarios and risk ranking.</div></div>
      <div class="pipeline-step"><div class="n">08</div><div class="t">Methods & limits</div><div class="d">Equations, validation roadmap, disclaimers.</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<br>", unsafe_allow_html=True)
callout(
    "<b>Research use only.</b> This platform is not a GMP-validated system. It must not be used "
    "for regulatory submissions, batch release or clinical decisions. Real production data are "
    "used under attribution and are not redistributed. Simulated and benchmark points are labelled "
    "as such everywhere."
)
footer()
