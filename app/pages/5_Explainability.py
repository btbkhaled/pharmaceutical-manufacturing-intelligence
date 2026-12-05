from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

for _parent in Path(__file__).resolve().parents:
    if (_parent / "bootstrap.py").exists():
        sys.path.insert(0, str(_parent))
        break
import pandas as pd
import streamlit as st

import bootstrap  # noqa: F401
from components.charts import bars
from components.data import load
from components.style import inject_css
from components.ui import callout, finding, footer, hero, section
from pharma_intel.calibration import load_calibration
from pharma_intel.simulator import default_process, default_virtual_formulation, simulate

st.set_page_config(page_title="Explainability · Pharma Intelligence", page_icon="🔍", layout="wide")
inject_css()

lek = load("lek_metrics.json")
fdt = load("fdt_metrics.json")
cal = load_calibration()

hero(
    "Explainability",
    "What drives the prediction — and does it make physical sense?",
    "SHAP shows model attribution, not causation. The simulator adds a mechanistic sanity check: "
    "the direction of each effect must agree with tablet-compression physics.",
    badges=[("SHAP", "bench"), ("Mechanistic checks", "real"), ("No causal claim", "neutral")],
)

section(
    "Model attribution",
    "SHAP on the real-data models",
    "Mean absolute SHAP values over a 300-row explanation sample. Feature names are cleaned for "
    "readability; one-hot levels are shown explicitly.",
)
c1, c2 = st.columns(2)
with c1:
    shap = lek.get("shap", {}).get("tbl_tensile", [])
    if shap:
        df = pd.DataFrame(shap)
        df["feature"] = df["feature"].str.replace("num__", "", regex=False).str.replace("cat__", "", regex=False)
        st.plotly_chart(
            bars(df.head(12), "feature", "mean_abs_shap",
                 title="Lek · tensile strength · XGBoost",
                 x_title="Mean |SHAP| (MPa)", y_title="Feature", height=420),
            use_container_width=True,
        )
with c2:
    shap = fdt.get("shap", {}).get("disintegration", [])
    if shap:
        df = pd.DataFrame(shap)
        df["feature"] = df["feature"].str.replace("num__", "", regex=False).str.replace("cat__", "", regex=False)
        st.plotly_chart(
            bars(df.head(12), "feature", "mean_abs_shap",
                 title="FDT · disintegration · XGBoost",
                 x_title="Mean |SHAP| (s)", y_title="Feature", height=420),
            use_container_width=True,
        )

st.caption(
    "SHAP values explain the model's output on the sampled data. Correlated features share "
    "attribution; a high SHAP value does not prove a causal effect."
)

st.markdown("---")
section(
    "Mechanistic consistency",
    "Change one thing. Check the sign.",
    "These are live simulator perturbations around the default virtual tablet. The expected sign is "
    "shown next to the observed sign. A mismatch would be a red flag.",
)
base_f = default_virtual_formulation()
base_p = default_process()


def run(f=base_f, p=base_p):
    return simulate(f, p, cal)


def check(name: str, low, high, expected: str, unit: str = "") -> dict:
    lo = run(*low)
    hi = run(*high)
    delta = hi.hardness_n - lo.hardness_n
    observed = "↑" if delta > 0 else "↓" if delta < 0 else "→"
    ok = (expected == "↑" and delta > 0) or (expected == "↓" and delta < 0)
    return {
        "Perturbation": name,
        "Expected": expected,
        "Observed": observed,
        "Δ hardness": f"{delta:+.1f} N",
        "Consistent": "✅" if ok else "⚠️",
    }


rows = []
rows.append(check(
    "Force 8 → 20 kN",
    (base_f, replace(base_p, force_kn=8.0)),
    (base_f, replace(base_p, force_kn=20.0)),
    "↑",
))
rows.append(check(
    "MCC 0.30 → 0.50",
    (replace(base_f, mcc_fraction=0.30), base_p),
    (replace(base_f, mcc_fraction=0.50), base_p),
    "↑",
))
rows.append(check(
    "MgSt 0.005 → 0.020",
    (replace(base_f, mgst_fraction=0.005), base_p),
    (replace(base_f, mgst_fraction=0.020), base_p),
    "↓",
))
rows.append(check(
    "Dwell 15 → 60 ms",
    (base_f, replace(base_p, dwell_ms=15.0)),
    (base_f, replace(base_p, dwell_ms=60.0)),
    "↑",
))
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
finding(
    "The simulator reproduces the expected signs: force and MCC increase strength, magnesium "
    "stearate reduces it, and longer dwell slightly increases strength. This is necessary but not "
    "sufficient evidence of validity."
)

st.markdown("---")
section(
    "One-at-a-time sensitivity",
    "Hardness tornado around the default scenario",
    "Each bar is the change in predicted hardness when one input moves between its low and high "
    "value, holding the others fixed. This is a local sensitivity, not a global Sobol decomposition.",
)
variants = [
    ("Force (8 → 20 kN)", run(base_f, replace(base_p, force_kn=8.0)).hardness_n,
     run(base_f, replace(base_p, force_kn=20.0)).hardness_n),
    ("MCC (0.30 → 0.50)", run(replace(base_f, mcc_fraction=0.30), base_p).hardness_n,
     run(replace(base_f, mcc_fraction=0.50), base_p).hardness_n),
    ("MgSt (0.005 → 0.020)", run(replace(base_f, mgst_fraction=0.005), base_p).hardness_n,
     run(replace(base_f, mgst_fraction=0.020), base_p).hardness_n),
    ("Dwell (15 → 60 ms)", run(base_f, replace(base_p, dwell_ms=15.0)).hardness_n,
     run(base_f, replace(base_p, dwell_ms=60.0)).hardness_n),
    ("CCS (0.01 → 0.05)", run(replace(base_f, ccs_fraction=0.01), base_p).hardness_n,
     run(replace(base_f, ccs_fraction=0.05), base_p).hardness_n),
    ("Speed (20 → 80 rpm)", run(base_f, replace(base_p, speed_rpm=20.0)).hardness_n,
     run(base_f, replace(base_p, speed_rpm=80.0)).hardness_n),
]
torn = pd.DataFrame(
    [{"variable": name, "low": low, "high": high, "range": abs(high - low)} for name, low, high in variants]
).sort_values("range")
torn["span"] = torn["high"] - torn["low"]
import plotly.graph_objects as go

fig = go.Figure()
fig.add_trace(go.Bar(x=torn["low"] - run(base_f, base_p).hardness_n, y=torn["variable"],
                     orientation="h", name="Low", marker_color="#38bdf8"))
fig.add_trace(go.Bar(x=torn["high"] - run(base_f, base_p).hardness_n, y=torn["variable"],
                     orientation="h", name="High", marker_color="#fbbf24"))
fig.update_layout(title="Hardness sensitivity (Δ from default)", barmode="relative",
                  xaxis_title="Δ hardness (N)", yaxis_title="")
fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                  plot_bgcolor="rgba(10,21,38,0.55)", height=420,
                  margin={"l": 40, "r": 20, "t": 50, "b": 40})
st.plotly_chart(fig, use_container_width=True)

with st.expander("Why SHAP is not a causal claim", expanded=False):
    st.markdown(
        """
        SHAP is a local attribution method for a fitted function. It answers: *given this model and
        this background sample, how much did each feature push the prediction?* It does not answer:
        *what happens in a real tablet press if we change this variable?* Correlated inputs, hidden
        confounders and dataset shift can all distort attribution. The mechanistic sign checks and
        the external validation are the guardrails.
        """
    )

callout(
    "The explainability page is a diagnostic, not a licence. A physically plausible explanation "
    "does not make the model GMP-validated or suitable for release."
)
footer()
