"""Thème visuel de l'application : CSS, palette, gabarit Plotly et petits composants HTML."""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Palette (cohérente avec le README et le PDF du projet)
INDIGO = "#6366F1"
INK = "#0F172A"
MUTED = "#64748B"
LINE = "#E2E8F0"
BG_SOFT = "#F8FAFC"
BLEU, VIOLET, ROSE, ORANGE, VERT = "#2563EB", "#7C3AED", "#DB2777", "#EA580C", "#059669"
GRIS = "#94A3B8"
ROUGE = "#E11D48"
COULEURS_APPRENANTS = {"S-learner": BLEU, "T-learner": ORANGE, "X-learner": VIOLET,
                       "DR-learner": VERT, "Règle métier": "#475569"}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, p, li, label, input, button, textarea, select {
  font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif !important;
}
code, pre, .stCode { font-family: 'JetBrains Mono', monospace !important; }
.block-container { padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1180px; }
h1, h2, h3 { letter-spacing: -0.02em; color: #0F172A; }
h2 { font-weight: 700 !important; }
[data-testid="stSidebar"] { background: #0B1220; }
[data-testid="stSidebar"] * { color: #CBD5E1 !important; }
[data-testid="stSidebarNav"] a span { font-weight: 500; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(99,102,241,.22) !important; border-radius: 10px; }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #FFFFFF !important; }
div[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 16px; padding: 16px 18px; box-shadow: 0 1px 2px rgba(15,23,42,.04); }
div[data-testid="stMetricLabel"] p { color: #64748B !important; font-weight: 600; font-size: .80rem; text-transform: uppercase; letter-spacing: .04em; }
div[data-testid="stMetricValue"] { font-weight: 800; color: #0F172A; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid #E2E8F0; }
.stTabs [data-baseweb="tab"] { height: 44px; padding: 0 16px; border-radius: 10px 10px 0 0; font-weight: 600; }
.stTabs [aria-selected="true"] { color: #4F46E5 !important; }
div[data-testid="stExpander"] { border: 1px solid #E2E8F0; border-radius: 14px; background: #FFFFFF; }
.stDataFrame { border-radius: 14px; overflow: hidden; }

.hero { position: relative; overflow: hidden; border-radius: 24px; padding: 46px 48px 40px;
  background: radial-gradient(circle at 85% 20%, rgba(99,102,241,.45), rgba(99,102,241,0) 45%),
              linear-gradient(135deg, #0B1220 0%, #151F38 100%); color: #FFFFFF; margin-bottom: 1.6rem; }
.hero::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 6px;
  background: linear-gradient(90deg, #2563EB 0 20%, #7C3AED 20% 40%, #DB2777 40% 60%, #EA580C 60% 80%, #059669 80% 100%); }
.hero .kicker { color: #A5B4FC; font-weight: 700; letter-spacing: .18em; font-size: .78rem; text-transform: uppercase; }
.hero h1 { color: #FFFFFF; font-size: 3.1rem; font-weight: 800; line-height: 1.05; margin: .55rem 0 .6rem; }
.hero p { color: #CBD5E1; font-size: 1.12rem; font-weight: 300; max-width: 720px; margin: 0; }
.hero .chips { margin-top: 1.4rem; display: flex; flex-wrap: wrap; gap: 8px; }
.hero .chip { border: 1px solid rgba(255,255,255,.18); background: rgba(255,255,255,.07); color: #E2E8F0;
  padding: 6px 14px; border-radius: 999px; font-size: .85rem; font-weight: 500; }

.page-head { margin: .2rem 0 1.4rem; }
.page-head .kicker { color: #6366F1; font-weight: 700; letter-spacing: .16em; font-size: .75rem; text-transform: uppercase; }
.page-head h1 { font-size: 2.3rem; font-weight: 800; margin: .3rem 0 .4rem; color: #0F172A; }
.page-head p { color: #475569; font-size: 1.05rem; font-weight: 300; max-width: 820px; margin: 0; }

.card { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 18px; padding: 20px 22px; height: 100%;
  box-shadow: 0 1px 2px rgba(15,23,42,.04); }
.card .tag { font-size: .72rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; }
.card h3 { margin: .35rem 0 .35rem; font-size: 1.2rem; font-weight: 700; }
.card p { color: #475569; margin: 0; font-size: .95rem; line-height: 1.55; }
.card.accent { border-top: 4px solid var(--c); }

.kpi { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 18px; padding: 18px 20px; height: 100%; }
.kpi .lab { color: #64748B; font-size: .74rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
.kpi .val { font-size: 2rem; font-weight: 800; color: #0F172A; line-height: 1.15; margin-top: .25rem; }
.kpi .sub { color: #64748B; font-size: .85rem; margin-top: .2rem; }
.kpi.good .val { color: #059669; } .kpi.bad .val { color: #E11D48; } .kpi.indigo .val { color: #4F46E5; }

.callout { border-radius: 14px; padding: 14px 18px; margin: .6rem 0 1rem; font-size: .95rem; line-height: 1.55;
  border: 1px solid; }
.callout.info { background: #EEF2FF; border-color: #C7D2FE; color: #312E81; }
.callout.ok { background: #ECFDF5; border-color: #A7F3D0; color: #064E3B; }
.callout.warn { background: #FFF7ED; border-color: #FED7AA; color: #7C2D12; }
.callout b { font-weight: 700; }

.step { display: flex; gap: 14px; align-items: flex-start; margin: .5rem 0; }
.step .n { flex: 0 0 30px; height: 30px; border-radius: 9px; background: #EEF2FF; color: #4F46E5;
  font-weight: 800; display: flex; align-items: center; justify-content: center; }
.step .t { color: #334155; line-height: 1.5; }
.step .t b { color: #0F172A; }

.pending { border: 1.5px dashed #CBD5E1; border-radius: 18px; padding: 26px 28px; background: #F8FAFC; }
.pending h4 { margin: 0 0 .4rem; font-size: 1.1rem; }
.pending p { color: #475569; margin: .2rem 0; }
.pending code { background: #EEF2FF; color: #4338CA; padding: 1px 6px; border-radius: 6px; }

.foot { color: #94A3B8; font-size: .8rem; margin-top: 3rem; padding-top: 1rem; border-top: 1px solid #E2E8F0; }
.legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }
</style>
"""


def appliquer_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------- composants

def _d(t: str) -> str:
    return t.replace("$", "&#36;")


def hero(kicker: str, titre: str, texte: str, chips: list[str] | None = None) -> None:
    puces = "".join(f'<span class="chip">{c}</span>' for c in (chips or []))
    st.markdown(f'<div class="hero"><div class="kicker">{kicker}</div><h1>{titre}</h1><p>{texte}</p>'
                f'<div class="chips">{puces}</div></div>', unsafe_allow_html=True)


def entete(kicker: str, titre: str, texte: str) -> None:
    st.markdown(f'<div class="page-head"><div class="kicker">{kicker}</div><h1>{titre}</h1><p>{texte}</p></div>',
                unsafe_allow_html=True)


def carte(tag: str, titre: str, texte: str, couleur: str = INDIGO) -> None:
    st.markdown(_d(f'<div class="card accent" style="--c:{couleur}"><div class="tag" style="color:{couleur}">{tag}</div>'
                   f'<h3>{titre}</h3><p>{texte}</p></div>'), unsafe_allow_html=True)


def kpi(label: str, valeur: str, sous: str = "", style: str = "") -> None:
    st.markdown(_d(f'<div class="kpi {style}"><div class="lab">{label}</div><div class="val">{valeur}</div>'
                   f'<div class="sub">{sous}</div></div>'), unsafe_allow_html=True)


def encadre(texte: str, genre: str = "info") -> None:
    st.markdown(_d(f'<div class="callout {genre}">{texte}</div>'), unsafe_allow_html=True)


def etapes(items: list[tuple[str, str]]) -> None:
    html = "".join(f'<div class="step"><div class="n">{i}</div><div class="t"><b>{t}</b> {d}</div></div>'
                   for i, (t, d) in enumerate(items, start=1))
    st.markdown(_d(html), unsafe_allow_html=True)


def en_attente(titre: str, texte: str, fonctions: list[str]) -> None:
    fx = " ".join(f"<code>{f}</code>" for f in fonctions)
    st.markdown(f'<div class="pending"><h4>⏳ {titre}</h4><p>{texte}</p><p style="margin-top:.6rem">'
                f'Fonctions attendues dans <code>projet_causal.py</code> : {fx}</p></div>', unsafe_allow_html=True)


def pied() -> None:
    st.markdown('<div class="foot">Projet Machine Learning causal · « Former, puis cibler » · '
                '<a href="https://github.com/mkh-dev/causal-ml-uplift-modeling" target="_blank">'
                'github.com/mkh-dev/causal-ml-uplift-modeling</a></div>', unsafe_allow_html=True)


def fmt_dollars(x: float, signe: bool = False) -> str:
    s = f"{x:+,.0f}" if signe else f"{x:,.0f}"
    return s.replace(",", " ").replace("-", "−") + " $"


# ----------------------------------------------------------------------------- Plotly

pio.templates["causal"] = go.layout.Template(layout=go.Layout(
    font=dict(family="Inter, -apple-system, Segoe UI, sans-serif", size=13, color="#334155"),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    colorway=[BLEU, ORANGE, VIOLET, VERT, ROSE, "#475569"],
    xaxis=dict(gridcolor="#EEF2F7", zerolinecolor="#CBD5E1", linecolor="#CBD5E1", ticks="outside", tickcolor="#CBD5E1"),
    yaxis=dict(gridcolor="#EEF2F7", zerolinecolor="#CBD5E1", linecolor="rgba(0,0,0,0)"),
    legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
                font=dict(size=12)),
    margin=dict(l=10, r=10, t=92, b=10),
    hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", bordercolor="#0F172A",
                    font_family="Inter, sans-serif"),
    title=dict(font=dict(size=15, color="#0F172A"), x=0, xanchor="left", y=0.985, yref="container", yanchor="top"),
))
pio.templates.default = "causal"
