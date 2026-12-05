from __future__ import annotations

import sys
from pathlib import Path

for _parent in Path(__file__).resolve().parents:
    if (_parent / "bootstrap.py").exists():
        sys.path.insert(0, str(_parent))
        break
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import bootstrap  # noqa: F401
from components.charts import apply_theme, line
from components.data import load
from components.style import inject_css
from components.ui import callout, footer, hero, metric_card, section
from pharma_intel.calibration import load_calibration
from pharma_intel.simulator import default_process, default_virtual_formulation, simulate

st.set_page_config(page_title="Compression simulator · Pharma Intelligence", page_icon="⚙️", layout="wide")
inject_css()

sim = load("simulator.json")
cal = load_calibration()
curves = sim.get("zenodo_curves", {})
validation = sim.get("validation", {})

hero(
    "Compression simulator",
    "Mechanistic curves, not a black box.",
    "Heckel densification, Ryshkewitch–Duckworth tensile strength and Fell–Newton hardness, "
    "calibrated on public compaction experiments. The simulator is a reduced-order model: useful "
    "for trends and trade-offs, not for batch release.",
    badges=[("Calibrated", "real"), ("Reduced-order", "bench"), ("Exploratory", "sim")],
)

section(
    "Calibration performance",
    "What transfers and what does not",
    "Leave-one-formulation-out on the 13 Zenodo systems and external transfer to the five Riga "
    "MCC/CaHPO₄ formulations.",
)
z = validation.get("zenodo_lofo", {})
r = validation.get("riga_external", {})
c1, c2, c3, c4 = st.columns(4)
with c1:
    metric_card("Density R²", f"{z.get('relative_density_r2', np.nan):.2f}",
                f"MAE {z.get('relative_density_mae', np.nan):.3f}")
with c2:
    metric_card("Tensile R²", f"{z.get('tensile_r2', np.nan):.2f}",
                f"MAE {z.get('tensile_mae_mpa', np.nan):.2f} MPa")
with c3:
    metric_card("Riga tensile", f"{r.get('tensile_spearman', np.nan):.2f}",
                f"MAE {r.get('tensile_mae_mpa', np.nan):.1f} MPa")
with c4:
    metric_card("Riga hardness", f"{r.get('hardness_spearman', np.nan):.2f}",
                f"MAE {r.get('hardness_mae_n', np.nan):.0f} N")

st.markdown("---")
section(
    "Density–pressure curves",
    "Public experiments and the fitted mixture rule",
    "Select a Zenodo formulation. Points are experimental density–pressure measurements; the line "
    "is the first-order mixture-rule prediction. The curve is shown in relative density.",
)
if curves:
    selected = st.selectbox("Formulation", list(curves.keys()), index=0)
    payload = curves[selected]
    pressure = np.array(payload["pressure_mpa"], dtype=float)
    density = np.array(payload["density_g_cm3"], dtype=float)
    rho = float(payload["true_density"])
    observed = density / rho

    # The selected formulations are known compositions; use the calibration rule
    # on the MCC/DCPD/PGS subspace where available.
    comp_map = {
        "MCC": {"mcc_fraction": 1.0, "dcpd_fraction": 0.0, "pgs_fraction": 0.0},
        "DCPD": {"mcc_fraction": 0.0, "dcpd_fraction": 1.0, "pgs_fraction": 0.0},
        "SEPISTAB": {"mcc_fraction": 0.0, "dcpd_fraction": 0.0, "pgs_fraction": 1.0},
        "MCC-DCPD 050-050": {"mcc_fraction": 0.5, "dcpd_fraction": 0.5, "pgs_fraction": 0.0},
        "MCC-DCPD-SEP 33-33-33": {"mcc_fraction": 1 / 3, "dcpd_fraction": 1 / 3, "pgs_fraction": 1 / 3},
    }
    comp = comp_map.get(selected, {"mcc_fraction": 1.0, "dcpd_fraction": 0.0, "pgs_fraction": 0.0})
    k = cal.heckel_k.predict(comp)
    a = cal.heckel_a.predict(comp)
    predicted = 1.0 - np.exp(-(k * pressure + a))
    mask = (pressure > 0.5) & np.isfinite(observed) & (observed > 0.02) & (observed < 0.995)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=pressure[mask], y=observed[mask], mode="markers",
                             name="Experiment", marker={"size": 5, "color": "#2dd4bf", "opacity": 0.7}))
    order = np.argsort(pressure[mask])
    fig.add_trace(go.Scatter(x=pressure[mask][order], y=predicted[mask][order], mode="lines",
                             name="Mixture-rule prediction",
                             line={"color": "#fbbf24", "width": 2.2}))
    fig.update_xaxes(title="Compaction pressure (MPa)")
    fig.update_yaxes(title="Relative density")
    fig.update_layout(title=f"{selected} · true density {rho:.3f} g/cm³")
    st.plotly_chart(apply_theme(fig, height=430), use_container_width=True)
else:
    st.info("No curve payload found. Run the export script.")

st.markdown("---")
section(
    "Virtual tablet force sweep",
    "The operating window is a trade-off, not a single optimum",
    "The default 25% paracetamol formulation is swept from 5 to 30 kN. The target band is "
    "illustrative: hardness 50–100 N, friability ≤ 1%, Q30 ≥ 80%.",
)
grid = pd.DataFrame(sim.get("virtual_force_grid", []))
if not grid.empty:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            line(grid, "force_kn", ["hardness_n"], title="Hardness vs force",
                 x_title="Force (kN)", y_title="Hardness (N)"),
            use_container_width=True,
        )
    with c2:
        st.plotly_chart(
            line(grid, "force_kn", ["porosity", "capping_risk"],
                 title="Porosity and capping risk vs force",
                 x_title="Force (kN)", y_title="Fraction"),
            use_container_width=True,
        )
    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(
            line(grid, "force_kn", ["friability_pct"], title="Friability vs force",
                 x_title="Force (kN)", y_title="Friability (%)"),
            use_container_width=True,
        )
    with c4:
        st.plotly_chart(
            line(grid, "force_kn", ["dissolution_q30_pct"], title="Q30 vs force",
                 x_title="Force (kN)", y_title="Q30 (%)"),
            use_container_width=True,
        )

st.markdown("---")
section("Live scenario", "Change force, speed and dwell", "")
c1, c2, c3 = st.columns(3)
force = c1.slider("Force (kN)", 5.0, 30.0, 12.0, 0.5)
speed = c2.slider("Speed (rpm)", 20.0, 80.0, 40.0, 1.0)
dwell = c3.slider("Dwell (ms)", 10.0, 80.0, 40.0, 1.0)
result = simulate(
    default_virtual_formulation(),
    type(default_process())(
        force_kn=force, precompression_kn=3.0, speed_rpm=speed, dwell_ms=dwell,
        punch_diameter_mm=9.0, tablet_weight_mg=300.0, fill_depth_mm=8.0,
    ),
    cal,
)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Porosity", f"{result.porosity:.3f}")
c2.metric("Tensile", f"{result.tensile_strength_mpa:.2f} MPa")
c3.metric("Hardness", f"{result.hardness_n:.0f} N")
c4.metric("Capping risk", f"{result.capping_risk:.2f}")

with st.expander("Equations and assumptions", expanded=False):
    st.markdown(
        r"""
        **Heckel densification**  
        $\ln\left(\frac{1}{1-D}\right) = K P + A$  
        $D$ is relative density, $P$ is compaction pressure, $K$ and $A$ are material/blend parameters.

        **Ryshkewitch–Duckworth tensile strength**  
        $\sigma_t = \sigma_0 \exp(-k_b \varepsilon)$  
        $\varepsilon$ is porosity.

        **Fell–Newton diametral hardness**  
        $\sigma_t = \frac{2F}{\pi D t}$ → $F = \frac{\sigma_t \pi D t}{2}$

        **Limits:** no DEM/FEM, no viscoelastic constitutive law, no validated capping criterion.
        """
    )

callout(
    "The Riga external test shows good rank transfer but poor absolute scale. This is a real "
    "limitation, not a bug to hide: mechanistic parameters are equipment- and material-specific. "
    "Any use for a new product requires experimental re-calibration."
)
footer()
