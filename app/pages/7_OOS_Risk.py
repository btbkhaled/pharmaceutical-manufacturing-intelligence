from __future__ import annotations

import sys
from pathlib import Path

for _parent in Path(__file__).resolve().parents:
    if (_parent / "bootstrap.py").exists():
        sys.path.insert(0, str(_parent))
        break
import pandas as pd
import streamlit as st

import bootstrap  # noqa: F401
from components.charts import box_distributions, risk_heatmap
from components.data import load
from components.style import inject_css
from components.ui import callout, finding, footer, hero, section

st.set_page_config(page_title="OOS & risk · Pharma Intelligence", page_icon="⚠️", layout="wide")
inject_css()

oos = load("oos.json")
scenarios = oos.get("scenarios", [])
specs = oos.get("specs", {})

hero(
    "Out-of-specification & risk",
    "Where the process breaks — and how confidently we can say it.",
    "Nine failure scenarios are propagated through the simulator with Monte Carlo uncertainty. "
    "The probabilities are model-based and exploratory because the production dataset contains only "
    "released batches.",
    badges=[("Simulated", "sim"), ("No real OOS events", "neutral"), ("Exploratory", "sim")],
)

section(
    "Specifications",
    "Illustrative virtual-tablet target profile",
    "These thresholds are defined for the case study. They are not a regulatory specification.",
)
s1, s2, s3, s4, s5 = st.columns(5)
s1.metric("Hardness", f"{specs.get('hardness_min_n', 50):.0f}–{specs.get('hardness_max_n', 100):.0f} N")
s2.metric("Friability", f"≤ {specs.get('friability_max_pct', 1.0):.1f} %")
s3.metric("Disintegration", f"≤ {specs.get('disintegration_max_s', 900):.0f} s")
s4.metric("Q30", f"≥ {specs.get('dissolution_q30_min_pct', 80):.0f} %")
s5.metric("Weight RSD", f"≤ {specs.get('weight_rsd_max_pct', 2.0):.1f} %")

st.markdown("---")
section(
    "Risk ranking",
    "Probability × severity",
    "Severity weights are transparent: dissolution 5, hardness 4, capping 4, friability 3, "
    "disintegration 3, weight/AV 2.",
)
ranking = pd.DataFrame(oos.get("ranking", []))
if not ranking.empty:
    display = ranking.copy()
    display["max_risk"] = display["max_risk"].map(lambda x: f"{x:.2f}")
    rename = {
        "p_hardness": "P(hardness)",
        "p_friability": "P(friability)",
        "p_disintegration": "P(disintegration)",
        "p_dissolution": "P(dissolution)",
        "p_weight_rsd": "P(weight RSD)",
        "p_acceptance_value": "P(AV)",
        "p_capping": "P(capping)",
    }
    display = display.rename(columns=rename)
    for col in rename.values():
        if col in display.columns:
            display[col] = display[col].map(lambda x: f"{x:.2%}")
    focus = ["id", "name", "max_risk", "risk_level", "P(hardness)", "P(dissolution)", "P(capping)"]
    st.dataframe(display[[c for c in focus if c in display.columns]],
                 use_container_width=True, hide_index=True)

st.markdown("---")
section(
    "Probability heatmap",
    "Which CQA fails in which scenario?",
    "Each cell is the model-based probability that the CQA falls outside its specification.",
)
if scenarios:
    st.plotly_chart(risk_heatmap(scenarios), use_container_width=True)

st.markdown("---")
section(
    "Scenario deep dive",
    "Distributions, not just a point probability",
    "Select a scenario to see the Monte Carlo mean and 5–95% interval for each CQA.",
)
if scenarios:
    names = {s["id"]: s["name"] for s in scenarios}
    chosen = st.selectbox("Scenario", list(names), format_func=names.get)
    scenario = next(s for s in scenarios if s["id"] == chosen)
    st.markdown(f"**{scenario['name']}** — {scenario['description']}")
    st.metric("Risk level", scenario["risk_level"].upper(),
              f"max risk score {scenario['max_risk']:.2f} / 20")
    st.plotly_chart(box_distributions(scenario["mc"]), use_container_width=True)
    probs = pd.DataFrame(
        [{"CQA": k, "P(OOS)": v, "severity": oos.get("severity", {}).get(k, 1),
          "risk": v * oos.get("severity", {}).get(k, 1)}
         for k, v in scenario["probabilities"].items()]
    )
    st.dataframe(probs, use_container_width=True, hide_index=True)

st.markdown("---")
section(
    "What would make this credible?",
    "The missing validation",
    "The Lek production dataset contains only released batches. There is no real OOS event to "
    "validate the probabilities. A credible next step is a prospective challenge study with "
    "deliberately low/high force and lubricant levels.",
)
finding(
    "The risk ranking is useful for prioritising experiments. It is not a release decision, not a "
    "control strategy and not evidence of GMP validation.",
    "warn",
)
finding(
    "The highest-risk scenarios are high magnesium stearate (dissolution), low force (hardness and "
    "capping) and high force (hardness above the upper limit). These are physically plausible "
    "failure modes, which is necessary but not sufficient.",
)
callout(
    "Do not use these probabilities for batch disposition. The model has not been validated against "
    "real OOS events, and the virtual formulation has not been manufactured."
)
footer()
