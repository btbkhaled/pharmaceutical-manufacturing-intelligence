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
from components.data import load
from components.style import inject_css
from components.ui import callout, finding, footer, hero, section

st.set_page_config(page_title="Methods & limits · Pharma Intelligence", page_icon="📚", layout="wide")
inject_css()

sim = load("simulator.json")
overview = load("overview.json")
val = sim.get("validation", {})

hero(
    "Methods, validation roadmap & limits",
    "The fine print is part of the product.",
    "Equations, data budget, regulatory crosswalk, the negative results and the experiments that "
    "would be needed to make the claims real.",
    badges=[("ICH Q8/Q9/Q10", "bench"), ("Research use only", "sim"), ("No GMP claim", "neutral")],
)

section(
    "Model equations",
    "What the simulator actually computes",
    "Every equation is inspectable. The parameters are calibrated on public experimental data or "
    "declared as literature anchors.",
)
c1, c2 = st.columns(2)
with c1:
    st.markdown(
        r"""
        **Heckel densification**

        $$\ln\left(\frac{1}{1-D}\right) = K P + A$$

        **Ryshkewitch–Duckworth tensile strength**

        $$\sigma_t = \sigma_0 \exp(-k_b \varepsilon)$$

        **Fell–Newton diametral hardness**

        $$\sigma_t = \frac{2F}{\pi D t} \quad\Rightarrow\quad F = \frac{\sigma_t \pi D t}{2}$$
        """
    )
with c2:
    st.markdown(
        r"""
        **Dissolution illustration (not validated)**

        $$Q(t) = Q_\infty\left[1-\exp\left(-k t^n\right)\right]$$

        **USP <905>-style acceptance value**

        $$AV = |M-\bar{X}| + k s$$

        **Elastic recovery**

        $$ER = a + b\cdot f_{MCC} + c\cdot F$$
        """
    )

st.markdown("---")
section(
    "Data budget",
    "1.47 GB downloaded, 1.9 GB hard cap",
    "The 16.9 GB Zenodo archive was refused. The selected files maximize scientific value per byte.",
)
budget = pd.DataFrame(
    [
        ("Zenodo pure compaction (raw)", "1.30 GB", "Heckel raw audit; pure MCC/DCPD/PGS"),
        ("Zenodo processed + true density", "0.11 GB", "RD constants, density–pressure tables"),
        ("Zenodo particle characterisation", "0.03 GB", "PSD and morphology descriptors"),
        ("Lek production", "0.03 GB", "1,005 batches + process time series"),
        ("FDT formulations", "0.0004 GB", "1,982 formulations"),
        ("Riga validation", "0.0001 GB", "5 formulations × 5 replicates"),
        ("Nat. Commun. benchmark", "0.004 GB", "546 validation points + 30k simulations"),
    ],
    columns=["Source", "Size", "Role"],
)
st.dataframe(budget, use_container_width=True, hide_index=True)

st.markdown("---")
section(
    "Independent validation",
    "What was held out",
    "The Zenodo evaluation refits the mixture rule without each formulation. The Riga evaluation "
    "never uses Riga tensile or hardness data for calibration.",
)
z = val.get("zenodo_lofo", {})
r = val.get("riga_external", {})
v = pd.DataFrame(
    [
        ("Zenodo · relative density", f"R² {z.get('relative_density_r2', float('nan')):.2f}",
         f"MAE {z.get('relative_density_mae', float('nan')):.3f}", "LOFO · 13 formulations"),
        ("Zenodo · tensile strength", f"R² {z.get('tensile_r2', float('nan')):.2f}",
         f"MAE {z.get('tensile_mae_mpa', float('nan')):.2f} MPa", "LOFO · 12 parameter sets"),
        ("Riga · tensile rank", f"ρ {r.get('tensile_spearman', float('nan')):.2f}",
         f"MAE {r.get('tensile_mae_mpa', float('nan')):.1f} MPa", "External · 25 tablets"),
        ("Riga · hardness rank", f"ρ {r.get('hardness_spearman', float('nan')):.2f}",
         f"MAE {r.get('hardness_mae_n', float('nan')):.0f} N", "External · 25 tablets"),
    ],
    columns=["Evaluation", "Rank/association", "Absolute error", "Design"],
)
st.dataframe(v, use_container_width=True, hide_index=True)
finding(
    "The Riga absolute scale failure is a central result. It shows that mechanistic parameters do "
    "not transfer across material grades and equipment without re-calibration.",
    "neg",
)

st.markdown("---")
section(
    "Validation roadmap",
    "What a real experimental follow-up would look like",
    "The in-silico candidates should be tested with a small, pre-registered DoE — not with a larger "
    "simulation.",
)
st.markdown(
    """
    **Proposed design (not executed)**

    | Element | Plan |
    |---|---|
    | Formulations | 3 candidates from the robust Pareto set |
    | Compression forces | 3 levels (e.g. 8, 14, 20 kN) |
    | Replicates | 3 tablets per condition (27 tablets) |
    | Uniformity | +10 tablets per candidate (30 extra) |
    | Measurements | weight, thickness, diameter, hardness, friability, disintegration, dissolution |
    | Acceptance | pre-registered CQA limits; report all outcomes, including failures |
    | Statistics | mixed model with formulation and force as fixed effects, run as random effect |
    | Cost | ~60 tablets + API/excipient consumption; no clinical or GMP claim |
    """
)

st.markdown("---")
section(
    "Regulatory crosswalk",
    "Aligned with the language of QbD, not a submission",
    "The project uses ICH vocabulary to structure the work. It does not claim compliance, validation "
    "or regulatory acceptance.",
)
reg = pd.DataFrame(
    [
        ("ICH Q8(R2)", "QbD, CQAs, CPPs, design space", "Structured the QTPP and the exploratory operating window"),
        ("ICH Q9(R1)", "Quality risk management", "FMEA-style severity and scenario ranking"),
        ("ICH Q10", "Pharmaceutical quality system", "Model lifecycle, versioning and change control"),
        ("USP <905>", "Uniformity of dosage units", "Acceptance-value illustration"),
        ("USP <711>", "Dissolution", "Q30 illustration, not a validated profile"),
        ("USP <1216>", "Tablet friability", "Friability target"),
        ("Ph. Eur. 2.9.1 / 2.9.3", "Friability / disintegration", "Reference methods"),
    ],
    columns=["Reference", "Topic", "How it is used"],
)
st.dataframe(reg, use_container_width=True, hide_index=True)

st.markdown("---")
section(
    "Limitations",
    "What this project does not establish",
    "The list is deliberately explicit. A portfolio project that hides its limits is not scientific.",
)
limitations = [
    "No GMP validation, no regulatory submission, no batch release use.",
    "The virtual tablet has not been manufactured; all virtual predictions are exploratory.",
    "The Riga absolute transfer fails; the simulator is not a general-purpose cross-equipment predictor.",
    "The FDT hardness and friability models do not beat the mean baseline across unseen APIs.",
    "The Lek dataset is one product family; the process model is not a general production model.",
    "Dissolution is a one-point production target plus an illustrative Weibull curve, not a full profile model.",
    "No real OOS events are available; OOS probabilities are model-based and unvalidated.",
    "Capping/lamination is a heuristic index, not a mechanistic failure criterion.",
    "No DEM/FEM, no viscoelastic constitutive law, no PAT/real-time control.",
    "SHAP is attribution, not causation.",
]
for item in limitations:
    st.markdown(f"- {item}")

callout(
    "Research use only. This platform is not a GMP-validated system and must not be used for "
    "regulatory submissions, batch release or clinical decisions. The next credible step is the "
    "experimental DoE above, not a larger model."
)
footer()
