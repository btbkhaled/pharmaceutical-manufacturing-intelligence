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
from components.charts import bars, parity
from components.data import load
from components.style import inject_css
from components.ui import callout, finding, footer, hero, section

st.set_page_config(page_title="Quality prediction · Pharma Intelligence", page_icon="📈", layout="wide")
inject_css()

lek = load("lek.json")
fdt = load("fdt.json")

hero(
    "Quality prediction",
    "Real-data models, with the baseline left in the room.",
    "Production and literature data are modelled separately. Validation respects time and API "
    "groups. If a model does not beat the mean baseline, the dashboard says so.",
    badges=[("Real production", "real"), ("Literature", "lit"), ("No leakage", "bench")],
)

tab_lek, tab_fdt = st.tabs(["Production · Lek", "Formulations · FDT"])

with tab_lek:
    metrics = lek.get("metrics", {}).get("metrics", {})
    targets = {
        "tbl_tensile": "Tablet tensile strength (MPa)",
        "dissolution_av": "Drug release average (%)",
        "tbl_rsd_weight": "Tablet weight RSD (%)",
    }
    target = st.selectbox("Target", list(targets), format_func=targets.get)
    table = pd.DataFrame(metrics.get(target, {})).T.reset_index().rename(columns={"index": "model"})
    table["MAE (95% CI)"] = table.apply(
        lambda r: f"{r['mae']:.3f} [{r.get('mae_ci_low', float('nan')):.3f}, {r.get('mae_ci_high', float('nan')):.3f}]",
        axis=1,
    )
    table["R² (95% CI)"] = table.apply(
        lambda r: f"{r['r2']:.2f} [{r.get('r2_ci_low', float('nan')):.2f}, {r.get('r2_ci_high', float('nan')):.2f}]",
        axis=1,
    )
    table["n"] = table["n"].astype(int)
    table["spearman"] = table["spearman"].map(lambda x: "—" if pd.isna(x) else f"{x:.3f}")
    table = table[["model", "MAE (95% CI)", "R² (95% CI)", "spearman", "n"]]
    st.dataframe(table, use_container_width=True, hide_index=True)
    best = lek.get("metrics", {}).get("best_model", {}).get(target, "xgb")
    beats = lek.get("metrics", {}).get("baseline_beaten", {}).get(target, False)
    if beats:
        finding(f"Best model <b>{best.upper()}</b> beats the mean baseline on the forward-in-time holdout.")
    else:
        finding("No model beats the mean baseline. The dashboard reports this as a negative result.", "neg")

    preds = pd.DataFrame(lek.get("predictions", []))
    if not preds.empty:
        sub = preds[(preds["target"] == target) & (preds["model"] == best)]
        st.plotly_chart(
            parity(
                sub,
                title=f"{targets.get(target, target)} · {best.upper()} · forward-in-time holdout",
                x_title="Observed",
                y_title="Predicted",
            ),
            use_container_width=True,
        )
    shap = lek.get("metrics", {}).get("shap", {}).get(target, [])
    if shap:
        df = pd.DataFrame(shap)
        df["feature"] = df["feature"].str.replace("num__", "", regex=False).str.replace("cat__", "", regex=False)
        st.plotly_chart(
            bars(df.head(14), "feature", "mean_abs_shap", title="SHAP · mean absolute impact",
                 x_title="Impact", y_title="Feature", height=430),
            use_container_width=True,
        )
    st.caption(
        "Features exclude post-compression tablet, coating, yield and release columns. "
        "The split is temporal (70% early batches / 30% later batches)."
    )

with tab_fdt:
    metrics = fdt.get("metrics", {}).get("metrics", {})
    targets = {
        "hardness": "Reported hardness",
        "friability": "Friability (%)",
        "disintegration": "Disintegration time (s)",
    }
    target = st.selectbox("Target ", list(targets), format_func=targets.get)
    table = pd.DataFrame(metrics.get(target, {})).T.reset_index().rename(columns={"index": "model"})
    table["MAE (95% CI)"] = table.apply(
        lambda r: f"{r['mae']:.3f} [{r.get('mae_ci_low', float('nan')):.3f}, {r.get('mae_ci_high', float('nan')):.3f}]",
        axis=1,
    )
    table["R² (95% CI)"] = table.apply(
        lambda r: f"{r['r2']:.2f} [{r.get('r2_ci_low', float('nan')):.2f}, {r.get('r2_ci_high', float('nan')):.2f}]",
        axis=1,
    )
    table["n"] = table["n"].astype(int)
    table["spearman"] = table["spearman"].map(lambda x: "—" if pd.isna(x) else f"{x:.3f}")
    table = table[["model", "MAE (95% CI)", "R² (95% CI)", "spearman", "n"]]
    st.dataframe(table, use_container_width=True, hide_index=True)
    best = fdt.get("metrics", {}).get("best_model", {}).get(target, "dummy")
    beats = fdt.get("metrics", {}).get("baseline_beaten", {}).get(target, False)
    if beats:
        finding(f"Best model <b>{best.upper()}</b> beats the mean baseline under group CV by API.")
    else:
        finding(
            "No formulation-only model beats the mean baseline for this target. Cross-study "
            "units and methods dominate; the result is retained as a negative finding.",
            "neg",
        )
    preds = pd.DataFrame(fdt.get("predictions", []))
    if not preds.empty:
        sub = preds[(preds["target"] == target) & (preds["model"] == best)]
        if len(sub):
            st.plotly_chart(
                parity(sub, color="group" if "group" in sub.columns else None,
                       title=f"{targets.get(target, target)} · {best.upper()} · GroupKFold by API",
                       x_title="Observed", y_title="Predicted"),
                use_container_width=True,
            )
    shap = fdt.get("metrics", {}).get("shap", {}).get(target, [])
    if shap:
        df = pd.DataFrame(shap)
        df["feature"] = df["feature"].str.replace("num__", "", regex=False).str.replace("cat__", "", regex=False)
        st.plotly_chart(
            bars(df.head(14), "feature", "mean_abs_shap", title="SHAP · mean absolute impact",
                 x_title="Impact", y_title="Feature", height=430),
            use_container_width=True,
        )
    st.caption(
        "Hardness is reported in heterogeneous units across source papers. The model is therefore "
        "evaluated with relative errors and rank correlation, not as an absolute N prediction."
    )

st.markdown("---")
section(
    "Reading the results",
    "What is good enough for what?",
    "A model can be useful for screening while remaining unsuitable for release. The page keeps "
    "that distinction explicit.",
)
finding("<b>Production tensile strength:</b> strong enough for process understanding and early warning, not for batch release.")
finding("<b>Production dissolution:</b> MAE improves slightly over the mean, but R² is unstable because the released-batch variance is small. Treat as a screening signal only.", "warn")
finding("<b>FDT disintegration:</b> modest but real group-CV signal (MAE 24.8 s vs 28.2 s baseline). Useful for prioritisation; not for specification setting.", "warn")
finding("<b>FDT hardness / friability:</b> no model beats the baseline. This is a genuine negative result and a warning against overclaiming literature-only models.", "neg")

callout(
    "All metrics are computed on held-out data. The Lek split is temporal; the FDT split is grouped "
    "by API. Hyperparameters were fixed a priori; no test-set tuning was performed. Small data means "
    "wide confidence intervals — the point estimates are not a guarantee."
)
footer()
