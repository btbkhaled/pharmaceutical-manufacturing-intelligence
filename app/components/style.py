"""Visual language for the Streamlit application."""

from __future__ import annotations

import streamlit as st

COLORS = {
    "bg": "#08111f",
    "bg2": "#0d192b",
    "card": "#101e32",
    "card2": "#14243c",
    "border": "#213754",
    "text": "#e7f0fb",
    "muted": "#8ea8c6",
    "teal": "#2dd4bf",
    "cyan": "#38bdf8",
    "amber": "#fbbf24",
    "red": "#fb7185",
    "green": "#34d399",
    "violet": "#a78bfa",
}

PLOTLY_COLORS = [
    COLORS["teal"],
    COLORS["cyan"],
    COLORS["amber"],
    COLORS["violet"],
    COLORS["red"],
    COLORS["green"],
]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {{
  --bg: {COLORS["bg"]};
  --card: {COLORS["card"]};
  --border: {COLORS["border"]};
  --text: {COLORS["text"]};
  --muted: {COLORS["muted"]};
  --teal: {COLORS["teal"]};
  --amber: {COLORS["amber"]};
}}

html, body, [class*="css"] {{
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
}}

.stApp {{
  background:
    radial-gradient(1200px 600px at 15% -10%, rgba(45,212,191,0.10), transparent 55%),
    radial-gradient(1000px 500px at 95% 0%, rgba(56,189,248,0.08), transparent 55%),
    linear-gradient(180deg, {COLORS["bg"]} 0%, #07101c 100%);
  color: var(--text);
}}

[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, #0a1526 0%, #08111f 100%);
  border-right: 1px solid var(--border);
}}

[data-testid="stSidebarNav"] a {{
  border-radius: 10px;
  margin: 2px 8px;
}}

[data-testid="stSidebarNav"] a:hover {{
  background: rgba(45,212,191,0.08);
}}

h1, h2, h3, h4 {{
  letter-spacing: -0.02em;
}}

h1 {{
  font-weight: 800;
}}

h2 {{
  font-weight: 700;
  margin-top: 1.2rem;
}}

h3 {{
  font-weight: 650;
}}

p, li {{
  color: #cfdded;
}}

a {{
  color: var(--teal);
}}

div[data-testid="stMetric"] {{
  background: linear-gradient(160deg, {COLORS["card"]} 0%, {COLORS["bg2"]} 100%);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 14px 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.18);
}}

div[data-testid="stMetricLabel"] {{
  color: var(--muted);
  font-size: 0.70rem;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  white-space: normal;
  line-height: 1.25;
}}

div[data-testid="stMetricValue"] {{
  color: var(--text);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 1.35rem;
  white-space: nowrap;
}}

div[data-testid="stMetricDelta"] {{
  font-family: 'IBM Plex Mono', monospace;
}}

.stTabs [data-baseweb="tab-list"] {{
  gap: 6px;
  border-bottom: 1px solid var(--border);
}}

.stTabs [data-baseweb="tab"] {{
  background: transparent;
  color: var(--muted);
  border-radius: 8px 8px 0 0;
  padding: 8px 14px;
}}

.stTabs [aria-selected="true"] {{
  background: rgba(45,212,191,0.08);
  color: var(--text);
  border-bottom: 2px solid var(--teal);
}}

.stButton > button {{
  background: linear-gradient(135deg, {COLORS["teal"]} 0%, #0ea5a0 100%);
  color: #04201d;
  border: none;
  border-radius: 10px;
  font-weight: 700;
  padding: 0.5rem 1rem;
}}

.stButton > button:hover {{
  filter: brightness(1.05);
  border: none;
}}

.stDownloadButton > button {{
  background: transparent;
  color: var(--teal);
  border: 1px solid var(--teal);
  border-radius: 10px;
}}

div[data-testid="stExpander"] {{
  border: 1px solid var(--border);
  border-radius: 12px;
  background: rgba(16,30,50,0.55);
}}

div[data-testid="stAlert"] {{
  border-radius: 12px;
}}

hr {{
  border-color: var(--border);
}}

code {{
  font-family: 'IBM Plex Mono', monospace;
  color: {COLORS["teal"]};
}}

.small-note {{
  color: var(--muted);
  font-size: 0.82rem;
  line-height: 1.5;
}}

.disclaimer {{
  border: 1px solid rgba(251,191,36,0.35);
  background: rgba(251,191,36,0.06);
  color: #fde7b0;
  padding: 12px 14px;
  border-radius: 12px;
  font-size: 0.84rem;
  line-height: 1.5;
}}

.hero {{
  border: 1px solid var(--border);
  border-radius: 22px;
  padding: 32px 34px;
  background:
    radial-gradient(800px 300px at 10% 0%, rgba(45,212,191,0.12), transparent 60%),
    linear-gradient(150deg, #0d1b2f 0%, #091322 70%);
  box-shadow: 0 24px 70px rgba(0,0,0,0.28);
  margin-bottom: 22px;
}}

.hero-eyebrow {{
  color: var(--teal);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  margin-bottom: 10px;
}}

.hero-title {{
  color: var(--text);
  font-size: clamp(2rem, 4vw, 3.35rem);
  font-weight: 800;
  line-height: 1.02;
  letter-spacing: -0.045em;
  margin: 0;
}}

.hero-sub {{
  color: #b8cbe0;
  font-size: 1.02rem;
  line-height: 1.6;
  max-width: 900px;
  margin-top: 14px;
}}

.hero-meta {{
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 20px;
}}

.badge {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border-radius: 999px;
  padding: 4px 10px;
  font-size: 0.72rem;
  font-weight: 650;
  letter-spacing: 0.02em;
  border: 1px solid var(--border);
  background: rgba(16,30,50,0.75);
  color: #c9d9eb;
  white-space: nowrap;
}}

.badge-real {{ border-color: rgba(52,211,153,0.45); color: #a7f3d0; background: rgba(52,211,153,0.08); }}
.badge-lit {{ border-color: rgba(56,189,248,0.45); color: #bae6fd; background: rgba(56,189,248,0.08); }}
.badge-sim {{ border-color: rgba(251,191,36,0.45); color: #fde68a; background: rgba(251,191,36,0.08); }}
.badge-bench {{ border-color: rgba(167,139,250,0.45); color: #ddd6fe; background: rgba(167,139,250,0.08); }}

.card {{
  background: linear-gradient(160deg, {COLORS["card"]} 0%, {COLORS["bg2"]} 100%);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 18px 18px 16px;
  height: 100%;
  box-shadow: 0 12px 32px rgba(0,0,0,0.16);
}}

.card-title {{
  color: var(--muted);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.10em;
  text-transform: uppercase;
  margin-bottom: 8px;
}}

.card-value {{
  color: var(--text);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 1.45rem;
  font-weight: 500;
  line-height: 1.15;
}}

.card-note {{
  color: var(--muted);
  font-size: 0.8rem;
  line-height: 1.45;
  margin-top: 6px;
}}

.section-kicker {{
  color: var(--teal);
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  margin-bottom: 2px;
}}

.section-title {{
  color: var(--text);
  font-size: 1.5rem;
  font-weight: 750;
  letter-spacing: -0.02em;
  margin: 0 0 8px 0;
}}

.section-sub {{
  color: var(--muted);
  font-size: 0.92rem;
  line-height: 1.55;
  margin-bottom: 16px;
}}

.pipeline {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
}}

.pipeline-step {{
  background: rgba(16,30,50,0.7);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 12px 14px;
}}

.pipeline-step .n {{
  color: var(--teal);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.75rem;
}}

.pipeline-step .t {{
  color: var(--text);
  font-size: 0.88rem;
  font-weight: 600;
  margin-top: 3px;
}}

.pipeline-step .d {{
  color: var(--muted);
  font-size: 0.76rem;
  line-height: 1.4;
  margin-top: 3px;
}}

.finding {{
  border-left: 3px solid var(--teal);
  padding: 4px 0 4px 12px;
  margin: 8px 0;
  color: #c7d8ea;
  font-size: 0.9rem;
  line-height: 1.5;
}}

.finding.warn {{ border-left-color: var(--amber); }}
.finding.neg {{ border-left-color: var(--red); }}

.footer {{
  color: #6f89a7;
  font-size: 0.76rem;
  line-height: 1.5;
  border-top: 1px solid var(--border);
  padding-top: 16px;
  margin-top: 32px;
}}

@media (max-width: 900px) {{
  .pipeline {{ grid-template-columns: 1fr 1fr; }}
  .hero {{ padding: 24px 20px; }}
}}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
