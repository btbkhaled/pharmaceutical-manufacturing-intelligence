"""Plotly chart helpers with a consistent scientific theme."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from components.style import COLORS, PLOTLY_COLORS


def apply_theme(fig: go.Figure, *, height: int = 380, legend: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,21,38,0.55)",
        font={"family": "Inter, sans-serif", "color": COLORS["text"], "size": 12},
        title={"font": {"size": 15, "color": COLORS["text"]}},
        margin={"l": 46, "r": 20, "t": 46, "b": 42},
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.18,
            "x": 0,
            "font": {"size": 10},
        },
        showlegend=legend,
        hoverlabel={"bgcolor": COLORS["card2"], "font": {"color": COLORS["text"]}},
    )
    fig.update_xaxes(gridcolor="rgba(33,55,84,0.55)", zerolinecolor="rgba(33,55,84,0.55)")
    fig.update_yaxes(gridcolor="rgba(33,55,84,0.55)", zerolinecolor="rgba(33,55,84,0.55)")
    return fig


def parity(
    df: pd.DataFrame,
    *,
    x: str = "observed",
    y: str = "predicted",
    color: str | None = None,
    title: str = "Observed vs predicted",
    x_title: str = "Observed",
    y_title: str = "Predicted",
    height: int = 380,
) -> go.Figure:
    fig = px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        color_discrete_sequence=PLOTLY_COLORS,
        opacity=0.72,
        title=title,
    )
    values = pd.concat([df[x], df[y]]).dropna()
    if len(values):
        lo, hi = float(values.min()), float(values.max())
        pad = (hi - lo) * 0.06 if hi > lo else 1.0
        fig.add_trace(
            go.Scatter(
                x=[lo - pad, hi + pad],
                y=[lo - pad, hi + pad],
                mode="lines",
                line={"color": COLORS["muted"], "dash": "dash", "width": 1},
                name="Identity",
                hoverinfo="skip",
            )
        )
        fig.update_xaxes(range=[lo - pad, hi + pad])
        fig.update_yaxes(range=[lo - pad, hi + pad])
    fig.update_xaxes(title=x_title)
    fig.update_yaxes(title=y_title)
    return apply_theme(fig, height=height)


def line(
    df: pd.DataFrame,
    x: str,
    y: str | list[str],
    *,
    title: str,
    x_title: str | None = None,
    y_title: str | None = None,
    height: int = 380,
    colors: list[str] | None = None,
) -> go.Figure:
    fig = go.Figure()
    ys = [y] if isinstance(y, str) else y
    palette = colors or PLOTLY_COLORS
    for i, col in enumerate(ys):
        fig.add_trace(
            go.Scatter(
                x=df[x],
                y=df[col],
                mode="lines+markers",
                name=col,
                line={"color": palette[i % len(palette)], "width": 2.2},
                marker={"size": 4},
            )
        )
    fig.update_layout(title=title)
    fig.update_xaxes(title=x_title or x)
    fig.update_yaxes(title=y_title or "")
    return apply_theme(fig, height=height)


def bars(
    df: pd.DataFrame,
    x: str,
    y: str,
    *,
    title: str,
    x_title: str | None = None,
    y_title: str | None = None,
    horizontal: bool = True,
    height: int = 380,
    color: str | None = None,
) -> go.Figure:
    if horizontal:
        fig = px.bar(
            df.sort_values(y),
            x=y,
            y=x,
            orientation="h",
            color=color,
            color_discrete_sequence=PLOTLY_COLORS,
            title=title,
        )
        fig.update_xaxes(title=y_title or y)
        fig.update_yaxes(title=x_title or x)
    else:
        fig = px.bar(
            df,
            x=x,
            y=y,
            color=color,
            color_discrete_sequence=PLOTLY_COLORS,
            title=title,
        )
        fig.update_xaxes(title=x_title or x)
        fig.update_yaxes(title=y_title or y)
    return apply_theme(fig, height=height, legend=color is not None)


def radar(
    labels: list[str],
    values: list[float],
    *,
    title: str = "Predicted quality profile",
    reference: list[float] | None = None,
    height: int = 380,
) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=values + [values[0]],
            theta=labels + [labels[0]],
            fill="toself",
            name="Prediction",
            line={"color": COLORS["teal"]},
            fillcolor="rgba(45,212,191,0.18)",
        )
    )
    if reference is not None:
        fig.add_trace(
            go.Scatterpolar(
                r=reference + [reference[0]],
                theta=labels + [labels[0]],
                fill="toself",
                name="Target / reference",
                line={"color": COLORS["amber"], "dash": "dot"},
                fillcolor="rgba(251,191,36,0.07)",
            )
        )
    fig.update_layout(
        title=title,
        polar={
            "bgcolor": "rgba(10,21,38,0.5)",
            "radialaxis": {"visible": True, "gridcolor": "rgba(33,55,84,0.7)"},
            "angularaxis": {"gridcolor": "rgba(33,55,84,0.7)"},
        },
    )
    return apply_theme(fig, height=height)


def composition_donut(composition: dict[str, float], *, height: int = 320) -> go.Figure:
    labels = [k for k, v in composition.items() if v > 0.0001]
    values = [v for k, v in composition.items() if v > 0.0001]
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.62,
            textinfo="label+percent",
            textfont={"size": 10},
            marker={"colors": PLOTLY_COLORS},
        )
    )
    fig.update_layout(title="Formulation composition", showlegend=False)
    return apply_theme(fig, height=height, legend=False)


def risk_heatmap(
    scenarios: list[dict],
    *,
    height: int = 420,
) -> go.Figure:
    names = [s["name"] for s in scenarios]
    cqas = ["hardness", "friability", "disintegration", "dissolution", "weight_rsd", "capping"]
    matrix = np.array(
        [[s["probabilities"].get(c, 0.0) for c in cqas] for s in scenarios], dtype=float
    )
    fig = go.Figure(
        go.Heatmap(
            z=matrix,
            x=cqas,
            y=names,
            colorscale=[
                [0.0, "#0b1a2c"],
                [0.15, "#134e4a"],
                [0.45, "#0f766e"],
                [0.70, "#f59e0b"],
                [1.0, "#fb7185"],
            ],
            zmin=0,
            zmax=1,
            colorbar={"title": "P(OOS)"},
            hovertemplate="%{y}<br>%{x}: %{z:.1%}<extra></extra>",
        )
    )
    fig.update_layout(title="Model-based probability of out-of-specification")
    return apply_theme(fig, height=height, legend=False)


def box_distributions(
    mc: dict[str, dict[str, float]],
    *,
    title: str = "Monte Carlo quality distributions",
    height: int = 380,
) -> go.Figure:
    labels = []
    means = []
    lows = []
    highs = []
    mapping = {
        "hardness_n": "Hardness (N)",
        "friability_pct": "Friability (%)",
        "disintegration_s": "Disintegration (s)",
        "dissolution_q30_pct": "Q30 (%)",
        "weight_rsd_pct": "Weight RSD (%)",
        "acceptance_value": "Acceptance value",
    }
    for key, label in mapping.items():
        if key not in mc:
            continue
        labels.append(label)
        means.append(mc[key]["mean"])
        lows.append(mc[key]["p05"])
        highs.append(mc[key]["p95"])
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=labels,
            y=means,
            marker_color=COLORS["teal"],
            error_y={"type": "data", "array": np.array(highs) - np.array(means),
                     "arrayminus": np.array(means) - np.array(lows), "color": COLORS["muted"]},
            name="Mean (5–95%)",
        )
    )
    fig.update_layout(title=title, yaxis_title="Value")
    return apply_theme(fig, height=height, legend=False)


def pareto_scatter(df: pd.DataFrame, *, height: int = 430) -> go.Figure:
    fig = px.scatter(
        df,
        x="hardness_n",
        y="friability_pct",
        color="disintegration_s",
        size="dissolution_q30_pct",
        color_continuous_scale=["#2dd4bf", "#38bdf8", "#a78bfa", "#fbbf24"],
        hover_data=["force_kn", "mcc", "lactose", "violation"],
        title="Pareto trade-off: hardness vs friability",
    )
    fig.update_xaxes(title="Hardness (N)")
    fig.update_yaxes(title="Friability (%)")
    return apply_theme(fig, height=height, legend=False)


def parallel(df: pd.DataFrame, dimensions: list[str], *, height: int = 430) -> go.Figure:
    fig = px.parallel_coordinates(
        df,
        dimensions=dimensions,
        color="hardness_n",
        color_continuous_scale=["#1e3a5f", "#2dd4bf", "#fbbf24"],
        title="Candidate trade-offs across formulation and process variables",
    )
    return apply_theme(fig, height=height, legend=False)
