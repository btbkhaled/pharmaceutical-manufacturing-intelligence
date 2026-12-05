"""Cached dashboard data access."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

APP_DATA = Path(__file__).resolve().parents[1] / "data"


@st.cache_data(show_spinner=False)
def load(name: str) -> dict:
    path = APP_DATA / name
    if not path.exists():
        return {}
    return json.loads(path.read_text())


@st.cache_data(show_spinner=False)
def load_text(name: str) -> str:
    path = APP_DATA / name
    return path.read_text() if path.exists() else ""
