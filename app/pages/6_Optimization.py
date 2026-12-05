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
from components.charts import parallel, pareto_scatter
from components.data import load
from components.style import inject_css
from components.ui import callout, finding, footer, hero, section

st.set_page_config(page_title="Optimization · Pharma Intelligence", page_icon="🎯", layout="wide")
inject_css()

opt = load("optimization.json")
summary = opt.get("summary", {})
trials = pd.DataFrame(opt.get("trials", []))

hero(
    "Optimization",
    "Find the trade-off, not a fake single optimum.",
    "A five-objective NSGA-II search over formulation fractions and process settings. The front is "
    "filtered for feasibility. The recommended candidates are in-silico hypotheses, not set-points.",
    badges=[("In silico", "sim"), ("NSGA-II", "bench"), ("Requires experiments", "neutral")],
)

specs = summary.get("specs", {})
c1, c2, c3, c4 = st.columns(4)
c1.metric("Trials", f"{summary.get('n_trials', 0):,}")
c2.metric("Pareto points", f"{summary.get('n_pareto', 0):,}")
c3.metric("Feasible Pareto", f"{summary.get('n_feasible_pareto', 0):,}")
c4.metric("Hardness target", f"{specs.get('hardness_min_n', 50):.0f}–{specs.get('hardness_max_n', 100):.0f} N")

st.markdown("---")
section(
    "Pareto landscape",
    "Hardness vs friability, coloured by disintegration",
    "Every point is a simulated formulation/process scenario. The feasible set is small because "
    "the constraints are deliberately tight.",
)
if not trials.empty:
    feasible = trials[trials["violation"] <= 1e-6] if "violation" in trials.columns else trials
    plot_df = feasible if len(feasible) > 2 else trials
    st.plotly_chart(pareto_scatter(plot_df), use_container_width=True)

st.markdown("---")
section(
    "Recommended candidates",
    "Ranked by a transparent weighted score",
    "The default score rewards hardness and Q30 and penalises friability and disintegration. "
    "The table is generated from the Pareto set, not from a black-box recommender.",
)
recommended = pd.DataFrame(summary.get("recommended", []))
if not recommended.empty:
    cols = ["trial", "mcc", "lactose", "dcpd", "ccs", "mgst", "force_kn", "speed_rpm", "dwell_ms",
            "hardness_n", "friability_pct", "disintegration_s", "dissolution_q30_pct",
            "capping_risk", "violation"]
    cols = [c for c in cols if c in recommended.columns]
    st.dataframe(recommended[cols].head(10), use_container_width=True, hide_index=True)

st.markdown("---")
section(
    "Re-rank with your priorities",
    "The “best” candidate depends on the objective.",
    "Move the weights and the ranking changes. This is the point: there is no universal optimum.",
)
if not trials.empty:
    w1, w2, w3, w4 = st.columns(4)
    wh = w1.slider("Hardness weight", 0.0, 1.0, 0.40, 0.05)
    wf = w2.slider("Friability weight", 0.0, 1.0, 0.25, 0.05)
    wd = w3.slider("Disintegration weight", 0.0, 1.0, 0.20, 0.05)
    wq = w4.slider("Q30 weight", 0.0, 1.0, 0.15, 0.05)
    total = wh + wf + wd + wq or 1.0
    df = trials.copy()
    df["user_score"] = (
        wh / total * df["hardness_n"] / 100.0
        - wf / total * df["friability_pct"]
        - wd / total * df["disintegration_s"] / 900.0
        + wq / total * df["dissolution_q30_pct"] / 100.0
    )
    if "violation" in df.columns:
        df = df[df["violation"] <= 1e-6]
    cols = ["hardness_n", "friability_pct", "disintegration_s", "dissolution_q30_pct",
            "force_kn", "mcc", "lactose", "dcpd", "ccs", "mgst", "user_score"]
    cols = [c for c in cols if c in df.columns]
    st.dataframe(df.sort_values("user_score", ascending=False)[cols].head(10),
                 use_container_width=True, hide_index=True)

st.markdown("---")
section(
    "Robustness",
    "The best mean is not always the best candidate",
    "The top candidates are re-simulated with 100 Monte Carlo perturbations (force ±5%, speed ±10%, "
    "dwell ±10%, MgSt variability). Robustness is a separate decision criterion.",
)
robust = pd.DataFrame(summary.get("robust", []))
if not robust.empty:
    cols = ["trial", "mcc", "lactose", "dcpd", "ccs", "mgst", "force_kn", "speed_rpm", "dwell_ms",
            "hardness_mean", "hardness_sd", "friability_mean", "disintegration_mean",
            "dissolution_mean", "capping_mean", "robust_score"]
    cols = [c for c in cols if c in robust.columns]
    st.dataframe(robust[cols].head(10), use_container_width=True, hide_index=True)

st.markdown("---")
section(
    "Trade-off geometry",
    "Parallel coordinates",
    "Each line is a feasible candidate. Crossing lines are the signature of genuine multi-objective "
    "trade-offs; a single dominant candidate would be suspicious.",
)
if not trials.empty:
    feasible = trials[trials["violation"] <= 1e-6] if "violation" in trials.columns else trials
    dims = [c for c in ["hardness_n", "friability_pct", "disintegration_s", "dissolution_q30_pct",
                        "force_kn", "mcc", "mgst"] if c in feasible.columns]
    if len(feasible) > 2 and len(dims) >= 3:
        st.plotly_chart(parallel(feasible.head(300), dims), use_container_width=True)

finding(
    "The feasible set is deliberately narrow: hardness 50–100 N, friability ≤ 1%, DT ≤ 900 s, "
    "Q30 ≥ 80%, weight RSD ≤ 2%, AV ≤ 15 and capping risk ≤ 0.5."
)
callout(
    "These are in-silico candidates for experimental follow-up. They are not manufacturing "
    "instructions, not a design space and not a GMP batch record. A real DoE is required."
)
footer()
