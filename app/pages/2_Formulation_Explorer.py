from __future__ import annotations

import sys
from pathlib import Path

for _parent in Path(__file__).resolve().parents:
    if (_parent / "bootstrap.py").exists():
        sys.path.insert(0, str(_parent))
        break
import numpy as np
import pandas as pd
import streamlit as st

import bootstrap  # noqa: F401
from components.charts import composition_donut, line, radar
from components.data import load
from components.style import inject_css
from components.ui import callout, footer, hero, metric_card, section
from pharma_intel.calibration import load_calibration
from pharma_intel.simulator import (
    Formulation,
    ProcessConditions,
    mcs_class,
    simulate,
    simulate_monte_carlo,
)

st.set_page_config(page_title="Formulation explorer · Pharma Intelligence", page_icon="🧪", layout="wide")
inject_css()

cal = load_calibration()
explorer = load("explorer.json")

hero(
    "Formulation explorer",
    "Change the formulation. Watch the quality profile move.",
    "This page runs the reduced-order simulator live. It is a mechanistic sandbox: the predictions "
    "are transparent, not validated. Formulation fractions are normalised to 100%.",
    badges=[("Simulated", "sim"), ("Mechanistic", "bench"), ("Research use only", "neutral")],
)

with st.sidebar:
    st.markdown("### Formulation")
    api = st.slider("API fraction", 0.10, 0.40, 0.25, 0.01,
                    help="Paracetamol is the virtual model API. High loads reduce compactability.")
    mcc = st.slider("MCC fraction", 0.05, 0.60, 0.405, 0.01,
                    help="Microcrystalline cellulose: plastic binder, main strength contributor.")
    lactose = st.slider("Lactose fraction", 0.02, 0.50, 0.30, 0.01,
                        help="Brittle filler; improves flow but can reduce strength at high load.")
    dcpd = st.slider("DCPD fraction", 0.00, 0.30, 0.00, 0.01,
                     help="Dibasic calcium phosphate: brittle, low compactability.")
    ccs = st.slider("Croscarmellose fraction", 0.005, 0.050, 0.030, 0.001,
                    help="Superdisintegrant: faster disintegration, often lower strength.")
    mgst = st.slider("Magnesium stearate fraction", 0.0025, 0.020, 0.010, 0.0005,
                     help="Hydrophobic lubricant: reduces ejection force, strength and dissolution.")
    silica = st.slider("Colloidal silica fraction", 0.000, 0.010, 0.005, 0.001,
                       help="Glidant; small effect on strength in this reduced-order model.")
    st.markdown("### Process")
    force = st.slider("Main compression force (kN)", 5.0, 30.0, 12.0, 0.5)
    speed = st.slider("Turret speed (rpm)", 20.0, 80.0, 40.0, 1.0)
    dwell = st.slider("Dwell time (ms)", 10.0, 80.0, 40.0, 1.0)


def build(api: float, mcc: float, lactose: float, dcpd: float, ccs: float, mgst: float, silica: float) -> Formulation:
    excipient_total = 1.0 - api - ccs - mgst - silica
    raw = np.array([mcc, lactose, dcpd], dtype=float)
    raw = raw / raw.sum() * max(excipient_total, 0.0)
    return Formulation(
        api_fraction=api,
        mcc_fraction=float(raw[0]),
        lactose_fraction=float(raw[1]),
        dcpd_fraction=float(raw[2]),
        ccs_fraction=ccs,
        mgst_fraction=mgst,
        silica_fraction=silica,
    )


formulation = build(api, mcc, lactose, dcpd, ccs, mgst, silica)
process = ProcessConditions(
    force_kn=force, precompression_kn=3.0, speed_rpm=speed, dwell_ms=dwell,
    punch_diameter_mm=9.0, tablet_weight_mg=300.0, fill_depth_mm=8.0,
)
result = simulate(formulation, process, cal)
mc = simulate_monte_carlo(formulation, process, n=120, seed=20261205, calibration=cal)

section("Live prediction", "Quality attributes and 90% Monte Carlo band", "")
c1, c2, c3 = st.columns(3)
with c1:
    metric_card("Hardness", f"{result.hardness_n:.0f} N",
                f"90% {mc['hardness_n']['p05']:.0f}–{mc['hardness_n']['p95']:.0f} N")
with c2:
    metric_card("Friability", f"{result.friability_pct:.2f} %",
                f"90% {mc['friability_pct']['p05']:.2f}–{mc['friability_pct']['p95']:.2f} %")
with c3:
    metric_card("Disintegration", f"{result.disintegration_s:.0f} s",
                f"90% {mc['disintegration_s']['p05']:.0f}–{mc['disintegration_s']['p95']:.0f} s")
c4, c5, c6 = st.columns(3)
with c4:
    metric_card("Q30", f"{result.dissolution_q30_pct:.0f} %",
                f"90% {mc['dissolution_q30_pct']['p05']:.0f}–{mc['dissolution_q30_pct']['p95']:.0f} %")
with c5:
    metric_card("Weight RSD", f"{result.weight_rsd_pct:.2f} %",
                f"90% {mc['weight_rsd_pct']['p05']:.2f}–{mc['weight_rsd_pct']['p95']:.2f} %")
with c6:
    metric_card("Capping risk", f"{result.capping_risk:.2f}", "heuristic 0–1 index")

left, right = st.columns([1.0, 1.0])
with left:
    labels = ["Hardness", "Low friability", "Fast DT", "Q30", "Low capping"]
    values = [
        min(100.0, result.hardness_n),
        max(0.0, 100.0 - result.friability_pct * 100),
        max(0.0, 100.0 - result.disintegration_s / 9.0),
        result.dissolution_q30_pct,
        max(0.0, 100.0 - result.capping_risk * 100),
    ]
    st.plotly_chart(radar(labels, values, title="Normalised quality profile"), use_container_width=True)
with right:
    comp = {
        "API": formulation.api_fraction,
        "MCC": formulation.mcc_fraction,
        "Lactose": formulation.lactose_fraction,
        "DCPD": formulation.dcpd_fraction,
        "CCS": formulation.ccs_fraction,
        "MgSt": formulation.mgst_fraction,
        "Silica": formulation.silica_fraction,
    }
    st.plotly_chart(composition_donut({k: v for k, v in comp.items() if v > 0}), use_container_width=True)
    st.markdown(
        f"**MCS screen:** {mcs_class(formulation, result)}  \n"
        f"**True density:** {result.true_density_g_cm3:.3f} g/cm³  \n"
        f"**Compaction pressure:** {result.compaction_pressure_mpa:.1f} MPa  \n"
        f"**Elastic recovery:** {result.elastic_recovery_pct:.1f}%"
    )

st.markdown("---")
section(
    "Force response",
    "Hardness, friability and dissolution trade-off",
    "The force sweep uses the current formulation at 26 force levels. The shaded region is the "
    "illustrative target window (50–100 N).",
)
grid = []
for f in np.linspace(5, 30, 26):
    r = simulate(
        formulation,
        ProcessConditions(
            force_kn=float(f), precompression_kn=3.0, speed_rpm=speed, dwell_ms=dwell,
            punch_diameter_mm=9.0, tablet_weight_mg=300.0, fill_depth_mm=8.0,
        ),
        cal,
    )
    grid.append(
        {
            "force_kn": float(f),
            "hardness_n": r.hardness_n,
            "friability_pct": r.friability_pct,
            "disintegration_s": r.disintegration_s,
            "dissolution_q30_pct": r.dissolution_q30_pct,
            "porosity": r.porosity,
            "capping_risk": r.capping_risk,
        }
    )
gdf = pd.DataFrame(grid)
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        line(gdf, "force_kn", ["hardness_n"], title="Hardness vs force", x_title="Force (kN)", y_title="Hardness (N)"),
        use_container_width=True,
    )
with c2:
    st.plotly_chart(
        line(gdf, "force_kn", ["friability_pct", "dissolution_q30_pct"],
             title="Friability and Q30 vs force", x_title="Force (kN)", y_title="%"),
        use_container_width=True,
    )

with st.expander("Applicability domain and assumptions", expanded=False):
    st.markdown(
        """
        - The mechanistic mixture rules were calibrated on **MCC / DCPD / PGS** systems.
        - Paracetamol and lactose use conservative literature anchors, not fitted parameters.
        - The formulation explorer is therefore an **extrapolation** outside the calibration space.
        - Friability, disintegration and Q30 are empirical shape multipliers, not mechanistic laws.
        - The capping index is a heuristic; it is not a validated failure criterion.
        - Use the prediction for **relative comparison and hypothesis generation**, not for release.
        """
    )

st.markdown("---")
section("Literature landscape", "Where does this formulation sit?", "FDT reference formulations are shown for context only; their hardness units are heterogeneous and not directly comparable.")
sample = pd.DataFrame(explorer.get("sample", []))
if not sample.empty:
    import plotly.express as px

    fig = px.scatter(
        sample, x="hardness", y="disintegration", color="api_name",
        hover_data=["dose_mg", "tablet_weight_mg"],
        title="FDT formulations: reported hardness vs disintegration",
        opacity=0.55,
    )
    fig.update_xaxes(title="Reported hardness (mixed units)")
    fig.update_yaxes(title="Disintegration time (s)")
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

callout(
    "The current point is simulated and outside the experimentally calibrated composition space. "
    "Do not read the numerical values as a prediction for a real product. The correct next step is "
    "an experimental DoE, not a larger extrapolation."
)
footer()
