"""Small HTML/Streamlit UI helpers."""

from __future__ import annotations

from typing import Literal

import streamlit as st

from components.style import COLORS


def badge(label: str, kind: Literal["real", "lit", "sim", "bench", "neutral"] = "neutral") -> str:
    cls = {
        "real": "badge badge-real",
        "lit": "badge badge-lit",
        "sim": "badge badge-sim",
        "bench": "badge badge-bench",
        "neutral": "badge",
    }[kind]
    return f'<span class="{cls}">{label}</span>'


def hero(
    eyebrow: str,
    title: str,
    subtitle: str,
    badges: list[tuple[str, str]] | None = None,
) -> None:
    badge_html = "".join(badge(label, kind) for label, kind in (badges or []))  # type: ignore[arg-type]
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-eyebrow">{eyebrow}</div>
          <div class="hero-title">{title}</div>
          <div class="hero-sub">{subtitle}</div>
          <div class="hero-meta">{badge_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(kicker: str, title: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div class="section-kicker">{kicker}</div>
        <div class="section-title">{title}</div>
        <div class="section-sub">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(title: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class="card">
          <div class="card-title">{title}</div>
          <div class="card-value">{value}</div>
          <div class="card-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def finding(text: str, kind: Literal["ok", "warn", "neg"] = "ok") -> None:
    cls = "finding" if kind == "ok" else f"finding {kind}"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def callout(text: str) -> None:
    st.markdown(f'<div class="disclaimer">{text}</div>', unsafe_allow_html=True)


def footer() -> None:
    st.markdown(
        """
        <div class="footer">
          <b>Pharmaceutical Manufacturing Intelligence</b> · Signature Project 03 ·
          Research use only. This platform is not a GMP-validated system and must not be
          used for regulatory submissions, batch release or clinical decisions.
          Data licences and provenance are documented in <code>docs/data_licenses.md</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_row(items: list[tuple[str, str, str]]) -> None:
    cols = st.columns(len(items))
    for col, (title, value, note) in zip(cols, items, strict=True):
        with col:
            metric_card(title, value, note)


def status_pill(ok: bool, ok_text: str, fail_text: str) -> str:
    color = COLORS["green"] if ok else COLORS["red"]
    text = ok_text if ok else fail_text
    return (
        f'<span class="badge" style="border-color:{color}55;color:{color};'
        f'background:{color}12">{text}</span>'
    )
