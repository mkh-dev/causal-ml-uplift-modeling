"""Identité visuelle : le cahier d'une enquête causale, sur fond blanc.

Encre bleue de stylo-plume pour le récit, stylo rouge pour les erreurs (le biais),
surligneur pour les chiffres clés, Post-it pour les choses à retenir, et les graphiques
« imprimés puis collés » dans le cahier avec un morceau de scotch.
"""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# ----------------------------------------------------------------------------- palette
ENCRE = "#1B3FA0"        # bleu stylo-plume : le récit, les traités
ENCRE_PALE = "#8FA4DC"
GRAPHITE = "#3D4650"     # crayon : les témoins
CRAYON = "#9AA3AD"       # crayon léger : la population générale
ROUGE = "#D1253A"        # stylo rouge : le biais, l'erreur
STABILO = "#FFE45E"      # surligneur jaune : chiffres clés
STABILO_VERT = "#A8E6C1"
STABILO_ROSE = "#FFB8CB"
POSTIT = "#FFF3A3"
POSTIT_BLEU = "#D8E7FF"
PAPIER = "#FDFDFB"
TEXTE = "#1E252B"

BLEU, VIOLET, ROSE, ORANGE, VERT = ENCRE, "#6C4AB6", "#C2185B", "#E07A1F", "#1E8A5A"
GRIS = CRAYON
COULEURS_APPRENANTS = {"S-learner": ENCRE, "T-learner": "#E07A1F", "X-learner": "#6C4AB6",
                       "DR-learner": "#1E8A5A", "Règle métier": ROUGE}

POLICES = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;"
           "12..96,800&family=IBM+Plex+Sans:wght@400;500;600&family=Caveat:wght@500;700&display=swap")

CSS = f"""
<style>
@import url('{POLICES}');
:root {{ --encre:{ENCRE}; --rouge:{ROUGE}; --stabilo:{STABILO}; --texte:{TEXTE}; }}
html, body, .stApp, p, li, label, input, button, textarea, select, .stMarkdown {{
  font-family: 'IBM Plex Sans', system-ui, sans-serif; color: {TEXTE};
}}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stDecoration"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] {{ display: none; }}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] {{ display: flex !important; visibility: visible !important; }}

/* --- la page : fond blanc uni ---------------------------------------------------------- */
.stApp, [data-testid="stMain"] {{ background: #FFFFFF; }}
.block-container {{ max-width: 1120px; padding: 2.4rem 2.4rem 5rem 2.4rem; }}
@media (max-width: 760px) {{ .block-container {{ padding: 1.4rem 1rem 4rem 1rem; }} }}

h1, h2, h3, h4 {{ font-family: 'Bricolage Grotesque', sans-serif; color: {ENCRE}; letter-spacing: -0.015em; }}
h2 {{ font-weight: 800 !important; font-size: 1.9rem !important; margin-top: 2.2rem !important; }}
h3 {{ font-weight: 600 !important; }}

/* --- barre latérale sobre --------------------------------------------------------------- */
[data-testid="stSidebar"] {{ background: #F7F7F5; border-right: 1px solid #E6E6E1; }}
[data-testid="stSidebar"] * {{ color: {TEXTE} !important; }}
[data-testid="stSidebarNav"] a {{ border-radius: 4px; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: {STABILO} !important; }}
[data-testid="stSidebarNav"] a[aria-current="page"] span, [data-testid="stSidebarNav"] a[aria-current="page"] p {{ font-weight: 600; }}
.etiquette {{ padding: 6px 4px 10px; margin: 4px 0 10px; border-bottom: 1px solid #E6E6E1; }}
.etiquette .l1, .etiquette .l2 {{ position: relative; color: {TEXTE} !important; }}
.etiquette .l1 {{ font-family: 'Caveat', cursive; font-size: 1.65rem; line-height: 1; color: {ENCRE} !important; }}
.etiquette .l2 {{ font-size: .78rem; margin-top: 4px; color: #4B5563 !important; }}

/* --- graphiques imprimés et collés au scotch ---------------------------------------- */
[data-testid="stPlotlyChart"] {{ background: #FFFFFF; padding: 0; border-radius: 4px; overflow: hidden;
  border: 1px solid #ECECE8; box-shadow: 0 6px 16px -12px rgba(30,37,43,.35); position: relative; margin-top: 10px; }}
[data-testid="stDataFrame"] {{ background: #FFFFFF; box-shadow: 0 1px 1px rgba(30,37,43,.08); }}

/* --- onglets : intercalaires --------------------------------------------------------- */
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; border-bottom: 2px solid {ENCRE}; }}
.stTabs [data-baseweb="tab"] {{ background: #EEF1FA; border-radius: 8px 8px 0 0; padding: 8px 16px; height: auto; }}
.stTabs button[data-baseweb="tab"][aria-selected="true"] {{ background-color: {ENCRE} !important; }}
.stTabs button[data-baseweb="tab"][aria-selected="true"] * {{ color: #FFFFFF !important; font-weight: 600; }}
.stTabs button[data-baseweb="tab"] * {{ color: {ENCRE}; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
div[data-testid="stExpander"] {{ background: #FFFFFF; border: 1px solid #D5D9E6; border-radius: 4px; }}

/* --- éléments du cahier --------------------------------------------------------------- */
.titre-page {{ margin: .4rem 0 1.6rem; }}
.titre-page .partie {{ font-family: 'Caveat', cursive; font-size: 1.7rem; color: {ROUGE}; line-height: 1; }}
.titre-page h1 {{ font-size: clamp(2.3rem, 5vw, 3.6rem); font-weight: 800; line-height: 1.02; margin: .2rem 0 .7rem; }}
.titre-page p {{ font-size: 1.12rem; line-height: 1.65; max-width: 64ch; color: #2F3842; }}

.surligne {{ background: linear-gradient(104deg, transparent .4em, var(--c, {STABILO}) .5em, var(--c, {STABILO}) 96%, transparent 100%);
  padding: 0 .3em; border-radius: .2em; -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
.note {{ font-family: 'Caveat', cursive; font-size: 1.45rem; line-height: 1.15; color: {ENCRE}; }}
.note.rouge {{ color: {ROUGE}; }}

.chiffres {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 26px 34px; margin: .4rem 0 1.4rem; }}
.chiffre .v {{ font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 2.35rem; line-height: 1.05; color: {TEXTE}; }}
.chiffre .v span {{ background: linear-gradient(transparent 52%, var(--c, {STABILO}) 52% 92%, transparent 92%); padding: 0 .08em; }}
.chiffre .t {{ font-size: .98rem; color: #2F3842; margin-top: .35rem; max-width: 30ch; }}
.chiffre .m {{ font-family: 'Caveat', cursive; font-size: 1.25rem; color: {ROUGE}; margin-top: .1rem; }}

.postit {{ background: {POSTIT}; padding: 18px 20px 16px; margin: 1rem 0 1.4rem; max-width: 560px; transform: rotate(-1.2deg);
  box-shadow: 0 10px 14px -10px rgba(60,50,0,.45); position: relative; font-size: 1rem; line-height: 1.55; }}
.postit.bleu {{ background: {POSTIT_BLEU}; transform: rotate(.9deg); box-shadow: 0 10px 14px -10px rgba(20,40,90,.35); }}
.postit.large {{ max-width: none; }}
.postit .tete {{ font-family: 'Caveat', cursive; font-size: 1.6rem; line-height: 1; color: {ENCRE}; margin-bottom: .35rem; }}

.fiche {{ background: #FFFFFF; padding: 16px 20px 18px 34px; position: relative; height: 100%;
  background-image: linear-gradient(90deg, transparent 22px, #F2A3AB 22px 23.5px, transparent 23.5px),
                    repeating-linear-gradient(0deg, transparent 0 25px, #DCE6F5 25px 26px);
  box-shadow: 0 1px 1px rgba(30,37,43,.1), 0 8px 16px -12px rgba(30,37,43,.35); line-height: 26px; }}
.fiche h4 {{ margin: 0 0 4px; font-size: 1.25rem; line-height: 26px; }}
.fiche p {{ margin: 0; color: #2F3842; line-height: 26px; }}

.etape {{ display: grid; grid-template-columns: 40px 1fr; gap: 12px; margin: 10px 0; align-items: start; }}
.etape .n {{ font-family: 'Caveat', cursive; font-size: 2rem; line-height: 1; color: {ROUGE}; text-align: right; }}
.etape .t {{ line-height: 1.6; }} .etape .t b {{ color: {ENCRE}; }}

.attente {{ border: 2px dashed {ENCRE_PALE}; padding: 22px 24px; background: rgba(255,255,255,.85); border-radius: 3px; }}
.attente .tete {{ font-family: 'Caveat', cursive; font-size: 1.7rem; color: {ENCRE}; line-height: 1.1; }}
.attente code {{ background: #EEF1FA; color: {ENCRE}; }}

.pied {{ margin-top: 3.5rem; font-family: 'Caveat', cursive; font-size: 1.3rem; color: #6B7280; }}
.pied a {{ color: {ENCRE}; }}
a {{ color: {ENCRE}; }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; transition: none !important; }} }}
</style>
"""


def appliquer_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def _d(t: str) -> str:
    """Échappe les $ (sinon Streamlit les lit comme des formules)."""
    return t.replace("$", "&#36;")


# ----------------------------------------------------------------------------- composants

def titre_page(partie: str, titre: str, texte: str) -> None:
    st.markdown(_d(f'<div class="titre-page"><div class="partie">{partie}</div><h1>{titre}</h1><p>{texte}</p></div>'),
                unsafe_allow_html=True)


def chiffres(items: list[tuple[str, str, str]], couleurs: list[str] | None = None) -> None:
    """items : (valeur, texte, note manuscrite). La valeur est surlignée."""
    couleurs = couleurs or [STABILO] * len(items)
    html = "".join(f'<div class="chiffre" style="--c:{c}"><div class="v"><span>{v}</span></div>'
                   f'<div class="t">{t}</div>' + (f'<div class="m">{m}</div>' if m else "") + "</div>"
                   for (v, t, m), c in zip(items, couleurs))
    st.markdown(_d(f'<div class="chiffres">{html}</div>'), unsafe_allow_html=True)


def postit(tete: str, texte: str, bleu: bool = False, large: bool = False) -> None:
    cls = "postit" + (" bleu" if bleu else "") + (" large" if large else "")
    st.markdown(_d(f'<div class="{cls}"><div class="tete">{tete}</div>{texte}</div>'), unsafe_allow_html=True)


def note(texte: str, rouge: bool = False) -> None:
    st.markdown(_d(f'<div class="note{" rouge" if rouge else ""}">{texte}</div>'), unsafe_allow_html=True)


def fiche(titre: str, texte: str) -> None:
    st.markdown(_d(f'<div class="fiche"><h4>{titre}</h4><p>{texte}</p></div>'), unsafe_allow_html=True)


def etapes(items: list[tuple[str, str]]) -> None:
    html = "".join(f'<div class="etape"><div class="n">{i}.</div><div class="t"><b>{t}</b> {d}</div></div>'
                   for i, (t, d) in enumerate(items, start=1))
    st.markdown(_d(html), unsafe_allow_html=True)


def en_attente(titre: str, texte: str, fonctions: list[str]) -> None:
    fx = ", ".join(f"<code>{f}</code>" for f in fonctions)
    st.markdown(_d(f'<div class="attente"><div class="tete">{titre}</div><p>{texte}</p>'
                   f'<p>Fonctions concernées dans <code>projet_causal.py</code> : {fx}.</p></div>'), unsafe_allow_html=True)


def pied() -> None:
    st.markdown('<div class="pied">Projet de Machine Learning causal, groupe 5. Code, tests et notebooks : '
                '<a href="https://github.com/mkh-dev/causal-ml-uplift-modeling" target="_blank">'
                'github.com/mkh-dev/causal-ml-uplift-modeling</a></div>', unsafe_allow_html=True)


def fmt_dollars(x: float, signe: bool = False) -> str:
    s = f"{x:+,.0f}" if signe else f"{x:,.0f}"
    return s.replace(",", " ").replace("-", "−") + " $"


# ----------------------------------------------------------------------------- Plotly : un tirage propre

pio.templates["cahier"] = go.layout.Template(layout=go.Layout(
    font=dict(family="IBM Plex Sans, system-ui, sans-serif", size=13, color=TEXTE),
    paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
    colorway=[ENCRE, ROUGE, GRAPHITE, "#E07A1F", "#1E8A5A", "#6C4AB6"],
    xaxis=dict(gridcolor="#EEF0F6", zerolinecolor="#9AA3AD", linecolor=TEXTE, linewidth=1.2, ticks="outside",
               tickcolor=TEXTE, title=dict(standoff=10)),
    yaxis=dict(gridcolor="#EEF0F6", zerolinecolor="#9AA3AD", linecolor="rgba(0,0,0,0)"),
    legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
                font=dict(size=12)),
    margin=dict(l=24, r=24, t=90, b=30),
    hoverlabel=dict(bgcolor=TEXTE, font_color="#FFFFFF", bordercolor=TEXTE, font_family="IBM Plex Sans"),
    title=dict(font=dict(family="Bricolage Grotesque, sans-serif", size=17, color=ENCRE), x=0, xanchor="left",
               y=0.985, yref="container", yanchor="top"),
))
pio.templates.default = "cahier"


def note_graphique(fig: go.Figure, x, y, texte: str, ax: float = 40, ay: float = -40, rouge: bool = False,
                   xref: str = "x", yref: str = "y") -> None:
    """Annotation manuscrite (Caveat) avec une flèche, comme une note au stylo sur le tirage."""
    coul = ROUGE if rouge else ENCRE
    fig.add_annotation(x=x, y=y, xref=xref, yref=yref, text=texte, showarrow=True, ax=ax, ay=ay,
                       arrowhead=2, arrowwidth=1.6, arrowcolor=coul,
                       font=dict(family="Caveat, cursive", size=21, color=coul), align="left")


def graphique(fig: go.Figure) -> None:
    """Affiche une figure Plotly avec le style du projet, fixé explicitement sur la figure
    (certaines versions de Streamlit remplacent sinon fond, police et marges)."""
    fig.update_layout(template=pio.templates["cahier"], paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                      font=dict(family="IBM Plex Sans, system-ui, sans-serif", size=13, color=TEXTE),
                      hoverlabel=dict(bgcolor=TEXTE, font_color="#FFFFFF", bordercolor=TEXTE))
    m = fig.layout.margin
    fig.update_layout(margin=dict(l=m.l if m.l is not None else 24, r=m.r if m.r is not None else 24,
                                  t=m.t if m.t is not None else 90, b=m.b if m.b is not None else 30))
    if fig.layout.title.text:
        fig.update_layout(title=dict(font=dict(family="Bricolage Grotesque, sans-serif", size=17, color=ENCRE),
                                     x=0.02, xanchor="left", y=0.97, yref="container", yanchor="top"))
    fig.update_xaxes(automargin=True, gridcolor="#EEF0F6", zerolinecolor="#9AA3AD", linecolor=TEXTE,
                     title_font=dict(size=13, color="#4B5563"))
    fig.update_yaxes(automargin=True, gridcolor="#EEF0F6", zerolinecolor="#9AA3AD",
                     title_font=dict(size=13, color="#4B5563"))
    st.plotly_chart(fig, width="stretch", theme=None)
