"""Identité visuelle (le cahier d'une enquête causale), en mode clair ou sombre, en français ou en anglais.

Encre bleue pour le récit, stylo rouge pour les erreurs (le biais), surligneur pour les chiffres clés,
Post-it pour les choses à retenir. Les couleurs ci-dessous sont mises à jour à chaque exécution par
`appliquer_theme()` selon le mode choisi dans la barre latérale.
"""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

POLICES = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;"
           "12..96,800&family=IBM+Plex+Sans:wght@400;500;600&family=Caveat:wght@500;700&display=swap")

PALETTES = {
    "clair": dict(ENCRE="#1B3FA0", ENCRE_PALE="#8FA4DC", GRAPHITE="#3D4650", CRAYON="#9AA3AD", ROUGE="#D1253A",
                  TEXTE="#1E252B", TEXTE2="#2F3842", MUET="#4B5563", FOND="#FFFFFF", FOND_LAT="#F7F7F5",
                  BORD="#E6E6E1", CARTE="#FFFFFF", GRILLE="#EEF0F6", ONGLET="#EEF1FA",
                  STABILO="#FFE45E", STABILO_VERT="#A8E6C1", STABILO_ROSE="#FFB8CB",
                  VIOLET="#6C4AB6", ROSE="#C2185B", ORANGE="#E07A1F", VERT="#1E8A5A"),
    "sombre": dict(ENCRE="#8EA8FF", ENCRE_PALE="#4C5F99", GRAPHITE="#C3CAD3", CRAYON="#6B7480", ROUGE="#FF6B7D",
                   TEXTE="#E8EAF0", TEXTE2="#C9CDD6", MUET="#9AA1AD", FOND="#12141A", FOND_LAT="#1A1D25",
                   BORD="#2A2E38", CARTE="#1A1D25", GRILLE="#262A34", ONGLET="#222634",
                   STABILO="rgba(255,228,94,.38)", STABILO_VERT="rgba(80,210,140,.35)",
                   STABILO_ROSE="rgba(255,120,160,.35)",
                   VIOLET="#B39CFF", ROSE="#FF7BB0", ORANGE="#FFA45C", VERT="#4FD18B"),
}
# Post-it : du vrai papier, identique dans les deux modes (texte toujours foncé dessus)
POSTIT, POSTIT_BLEU, ENCRE_PAPIER, TEXTE_PAPIER = "#FFF3A3", "#D8E7FF", "#1B3FA0", "#1E252B"

# valeurs par défaut (mode clair), remplacées par appliquer_theme()
globals().update(PALETTES["clair"])
MODE, LANGUE = "clair", "fr"
COULEURS_APPRENANTS: dict = {}


# ----------------------------------------------------------------------------- langue

def t(fr: str, en: str) -> str:
    """Texte dans la langue choisie."""
    return en if LANGUE == "en" else fr


def nombre(x: float, decimales: int = 0, signe: bool = False) -> str:
    s = f"{x:{'+' if signe else ''},.{decimales}f}"
    if LANGUE == "fr":
        s = s.replace(",", " ").replace(".", ",")
    return s.replace("-", "−")


def fmt_dollars(x: float, signe: bool = False) -> str:
    if LANGUE == "en":
        s = f"{abs(x):,.0f}"
        prefixe = ("+" if x >= 0 else "−") if signe else ("−" if x < 0 else "")
        return f"{prefixe}${s}"
    return nombre(x, 0, signe) + " $"


def pourcent(x: float, decimales: int = 0) -> str:
    return nombre(x * 100, decimales) + (" %" if LANGUE == "fr" else "%")


# ----------------------------------------------------------------------------- application du thème

def _css() -> str:
    g = globals()
    return f"""
<style>
@import url('{POLICES}');
html, body, .stApp, p, li, label, input, button, textarea, select, .stMarkdown {{
  font-family: 'IBM Plex Sans', system-ui, sans-serif; color: {TEXTE};
}}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stDecoration"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] {{ display: none; }}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] {{ display: flex !important; visibility: visible !important; }}
[data-testid="stExpandSidebarButton"] *, [data-testid="stSidebarCollapseButton"] * {{ color: {TEXTE} !important; }}

.stApp, [data-testid="stMain"] {{ background: {FOND}; }}
.block-container {{ max-width: 1120px; padding: 2.4rem 2.4rem 5rem 2.4rem; }}
@media (max-width: 760px) {{ .block-container {{ padding: 1.4rem 1rem 4rem 1rem; }} }}
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] {{ color: {TEXTE}; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {{ color: {MUET} !important; }}
.katex {{ color: {TEXTE}; }}
code {{ background: {ONGLET}; color: {ENCRE}; }}

h1, h2, h3, h4 {{ font-family: 'Bricolage Grotesque', sans-serif; color: {ENCRE}; letter-spacing: -0.015em; }}
h2 {{ font-weight: 800 !important; font-size: 1.9rem !important; margin-top: 2.2rem !important; }}
h3 {{ font-weight: 600 !important; }}

/* --- barre latérale ---------------------------------------------------------------------- */
[data-testid="stSidebar"] {{ background: {FOND_LAT}; border-right: 1px solid {BORD}; }}
[data-testid="stSidebar"] * {{ color: {TEXTE} !important; }}
[data-testid="stSidebarNav"] a {{ border-radius: 4px; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: {STABILO} !important; }}
[data-testid="stSidebarNav"] a[aria-current="page"] span, [data-testid="stSidebarNav"] a[aria-current="page"] p {{ font-weight: 600; }}
.etiquette {{ padding: 6px 4px 10px; margin: 4px 0 10px; border-bottom: 1px solid {BORD}; }}
.etiquette .l1 {{ font-family: 'Caveat', cursive; font-size: 1.65rem; line-height: 1; color: {ENCRE} !important; }}
.etiquette .l2 {{ font-size: .78rem; margin-top: 4px; color: {MUET} !important; }}

/* --- widgets (lisibles dans les deux modes) ------------------------------------------------- */
[data-testid^="stBaseButton-segmented_control"] {{ background: {CARTE} !important; border-color: {BORD} !important; }}
[data-testid^="stBaseButton-segmented_control"] * {{ color: {TEXTE} !important; }}
[data-testid="stBaseButton-segmented_controlActive"] {{ background: {ONGLET} !important; border-color: {ENCRE} !important; }}
[data-baseweb="select"] > div {{ background: {CARTE} !important; border-color: {BORD} !important; color: {TEXTE} !important; }}
[data-baseweb="select"] * {{ color: {TEXTE} !important; }}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li {{ background: {CARTE} !important; color: {TEXTE} !important; }}
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"], [data-testid="stSliderThumbValue"] {{ color: {TEXTE} !important; }}
div[data-testid="stExpander"] {{ background: {CARTE}; border: 1px solid {BORD}; border-radius: 4px; }}
div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary * {{ color: {TEXTE} !important; }}
[data-testid="stPageLink"] a * {{ color: {ENCRE} !important; }}

/* --- graphiques et tableaux -------------------------------------------------------------- */
[data-testid="stPlotlyChart"] {{ background: {CARTE}; padding: 0; border-radius: 4px; overflow: hidden;
  border: 1px solid {BORD}; box-shadow: 0 6px 16px -12px rgba(0,0,0,.35); margin-top: 10px; }}
table.tab {{ width: 100%; border-collapse: collapse; background: {CARTE}; border: 1px solid {BORD}; font-size: .95rem; }}
table.tab th {{ text-align: left; padding: 9px 12px; color: {ENCRE}; border-bottom: 2px solid {ENCRE}; font-weight: 600; }}
table.tab td {{ padding: 8px 12px; border-bottom: 1px solid {BORD}; color: {TEXTE}; }}
table.tab td.n {{ text-align: right; font-variant-numeric: tabular-nums; }}

/* --- onglets ------------------------------------------------------------------------------ */
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; border-bottom: 2px solid {ENCRE}; }}
.stTabs [data-baseweb="tab"] {{ background: {ONGLET}; border-radius: 8px 8px 0 0; padding: 8px 16px; height: auto; }}
.stTabs button[data-baseweb="tab"][aria-selected="true"] {{ background-color: {ENCRE} !important; }}
.stTabs button[data-baseweb="tab"][aria-selected="true"] * {{ color: {FOND} !important; font-weight: 600; }}
.stTabs button[data-baseweb="tab"] * {{ color: {ENCRE}; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}

/* --- éléments du cahier ------------------------------------------------------------------- */
.titre-page {{ margin: .4rem 0 1.6rem; }}
.titre-page .partie {{ font-family: 'Caveat', cursive; font-size: 1.7rem; color: {ROUGE}; line-height: 1; }}
.titre-page h1 {{ font-size: clamp(2.3rem, 5vw, 3.6rem); font-weight: 800; line-height: 1.02; margin: .2rem 0 .7rem; }}
.titre-page p {{ font-size: 1.12rem; line-height: 1.65; max-width: 64ch; color: {TEXTE2}; }}
.note {{ font-family: 'Caveat', cursive; font-size: 1.45rem; line-height: 1.15; color: {ENCRE}; }}
.note.rouge {{ color: {ROUGE}; }}
.chiffres {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 26px 34px; margin: .4rem 0 1.4rem; }}
.chiffre .v {{ font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 2.35rem; line-height: 1.05; color: {TEXTE}; }}
.chiffre .v span {{ background: linear-gradient(transparent 52%, var(--c, {STABILO}) 52% 92%, transparent 92%); padding: 0 .08em; }}
.chiffre .t {{ font-size: .98rem; color: {TEXTE2}; margin-top: .35rem; max-width: 30ch; }}
.chiffre .m {{ font-family: 'Caveat', cursive; font-size: 1.25rem; color: {ROUGE}; margin-top: .1rem; }}
.postit {{ background: {POSTIT}; padding: 18px 20px 16px; margin: 1rem 0 1.4rem; max-width: 560px; transform: rotate(-1.2deg);
  box-shadow: 0 10px 14px -10px rgba(0,0,0,.45); font-size: 1rem; line-height: 1.55; color: {TEXTE_PAPIER}; }}
.postit, .postit * {{ color: {TEXTE_PAPIER} !important; }}
.postit.bleu {{ background: {POSTIT_BLEU}; transform: rotate(.9deg); }}
.postit.large {{ max-width: none; }}
.postit .tete {{ font-family: 'Caveat', cursive; font-size: 1.6rem; line-height: 1; color: {ENCRE_PAPIER} !important; margin-bottom: .35rem; }}
.etape {{ display: grid; grid-template-columns: 40px 1fr; gap: 12px; margin: 10px 0; align-items: start; }}
.etape .n {{ font-family: 'Caveat', cursive; font-size: 2rem; line-height: 1; color: {ROUGE}; text-align: right; }}
.etape .t {{ line-height: 1.6; color: {TEXTE}; }} .etape .t b {{ color: {ENCRE}; }}
.attente {{ border: 2px dashed {ENCRE_PALE}; padding: 22px 24px; background: {CARTE}; border-radius: 3px; }}
.attente .tete {{ font-family: 'Caveat', cursive; font-size: 1.7rem; color: {ENCRE}; line-height: 1.1; }}
.pied {{ margin-top: 3.5rem; font-family: 'Caveat', cursive; font-size: 1.3rem; color: {MUET}; }}
.pied a, a {{ color: {ENCRE}; }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; transition: none !important; }} }}
</style>
"""


def appliquer_theme(mode: str = "clair", langue: str = "fr") -> None:
    """Met à jour la palette (variables du module), le gabarit Plotly et le CSS pour cette exécution."""
    global MODE, LANGUE, BLEU, GRIS, COULEURS_APPRENANTS
    MODE = mode if mode in PALETTES else "clair"
    LANGUE = langue if langue in ("fr", "en") else "fr"
    globals().update(PALETTES[MODE])
    BLEU, GRIS = ENCRE, CRAYON
    COULEURS_APPRENANTS = {"S-learner": ENCRE, "T-learner": ORANGE, "X-learner": VIOLET, "DR-learner": VERT,
                           "Règle métier": ROUGE}
    pio.templates["cahier"] = go.layout.Template(layout=go.Layout(
        font=dict(family="IBM Plex Sans, system-ui, sans-serif", size=13, color=TEXTE),
        paper_bgcolor=CARTE, plot_bgcolor=CARTE,
        colorway=[ENCRE, ROUGE, GRAPHITE, ORANGE, VERT, VIOLET],
        xaxis=dict(gridcolor=GRILLE, zerolinecolor=CRAYON, linecolor=TEXTE, linewidth=1.2, ticks="outside",
                   tickcolor=TEXTE, title=dict(standoff=10)),
        yaxis=dict(gridcolor=GRILLE, zerolinecolor=CRAYON, linecolor="rgba(0,0,0,0)"),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
                    font=dict(size=12)),
        margin=dict(l=24, r=24, t=90, b=30),
    ))
    pio.templates.default = "cahier"
    st.markdown(_css(), unsafe_allow_html=True)


def _d(texte: str) -> str:
    """Échappe les $ (sinon Streamlit les lit comme des formules)."""
    return texte.replace("$", "&#36;")


# ----------------------------------------------------------------------------- composants

def titre_page(partie: str, titre: str, texte: str) -> None:
    st.markdown(_d(f'<div class="titre-page"><div class="partie">{partie}</div><h1>{titre}</h1><p>{texte}</p></div>'),
                unsafe_allow_html=True)


def chiffres(items: list[tuple[str, str, str]], couleurs: list[str] | None = None) -> None:
    """items : (valeur, texte, note manuscrite). La valeur est surlignée."""
    couleurs = couleurs or [STABILO] * len(items)
    html = "".join(f'<div class="chiffre" style="--c:{c}"><div class="v"><span>{v}</span></div>'
                   f'<div class="t">{tx}</div>' + (f'<div class="m">{m}</div>' if m else "") + "</div>"
                   for (v, tx, m), c in zip(items, couleurs))
    st.markdown(_d(f'<div class="chiffres">{html}</div>'), unsafe_allow_html=True)


def postit(tete: str, texte: str, bleu: bool = False, large: bool = False) -> None:
    cls = "postit" + (" bleu" if bleu else "") + (" large" if large else "")
    st.markdown(_d(f'<div class="{cls}"><div class="tete">{tete}</div>{texte}</div>'), unsafe_allow_html=True)


def note(texte: str, rouge: bool = False) -> None:
    st.markdown(_d(f'<div class="note{" rouge" if rouge else ""}">{texte}</div>'), unsafe_allow_html=True)


def etapes(items: list[tuple[str, str]]) -> None:
    html = "".join(f'<div class="etape"><div class="n">{i}.</div><div class="t"><b>{a}</b> {b}</div></div>'
                   for i, (a, b) in enumerate(items, start=1))
    st.markdown(_d(html), unsafe_allow_html=True)


def tableau(entetes: list[str], lignes: list[list], numeriques: set[int] | None = None) -> None:
    """Petit tableau HTML lisible en mode clair comme en mode sombre."""
    numeriques = numeriques or set()
    tete = "".join(f"<th>{h}</th>" for h in entetes)
    corps = "".join("<tr>" + "".join(f'<td class="{"n" if j in numeriques else ""}">{v}</td>'
                                      for j, v in enumerate(l)) + "</tr>" for l in lignes)
    st.markdown(_d(f'<table class="tab"><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table>'),
                unsafe_allow_html=True)


def en_attente(titre: str, texte: str, fonctions: list[str]) -> None:
    fx = ", ".join(f"<code>{f}</code>" for f in fonctions)
    lab = t("Fonctions concernées dans", "Functions involved in")
    st.markdown(_d(f'<div class="attente"><div class="tete">{titre}</div><p>{texte}</p>'
                   f'<p>{lab} <code>projet_causal.py</code> : {fx}.</p></div>'), unsafe_allow_html=True)


def pied() -> None:
    st.markdown(f'<div class="pied">{t("Projet de Machine Learning causal, groupe 5. Code, tests et notebooks :", "Causal Machine Learning project, group 5. Code, tests and notebooks:")} '
                '<a href="https://github.com/mkh-dev/causal-ml-uplift-modeling" target="_blank">'
                'github.com/mkh-dev/causal-ml-uplift-modeling</a></div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------------- Plotly

def note_graphique(fig: go.Figure, x, y, texte: str, ax: float = 40, ay: float = -40, rouge: bool = False,
                   xref: str = "x", yref: str = "y") -> None:
    """Annotation manuscrite (Caveat) avec une flèche, comme une note au stylo."""
    coul = ROUGE if rouge else ENCRE
    fig.add_annotation(x=x, y=y, xref=xref, yref=yref, text=texte, showarrow=True, ax=ax, ay=ay,
                       arrowhead=2, arrowwidth=1.6, arrowcolor=coul,
                       font=dict(family="Caveat, cursive", size=21, color=coul), align="left")


def graphique(fig: go.Figure) -> None:
    """Affiche une figure Plotly avec le style du projet, fixé explicitement sur la figure
    (certaines versions de Streamlit remplacent sinon fond, police et marges)."""
    fig.update_layout(template=pio.templates["cahier"], paper_bgcolor=CARTE, plot_bgcolor=CARTE,
                      font=dict(family="IBM Plex Sans, system-ui, sans-serif", size=13, color=TEXTE),
                      hoverlabel=dict(bgcolor=TEXTE, font_color=FOND, bordercolor=TEXTE),
                      separators=", " if LANGUE == "fr" else ".,")
    m = fig.layout.margin
    fig.update_layout(margin=dict(l=m.l if m.l is not None else 24, r=m.r if m.r is not None else 24,
                                  t=m.t if m.t is not None else 90, b=m.b if m.b is not None else 30))
    if fig.layout.title.text:
        fig.update_layout(title=dict(font=dict(family="Bricolage Grotesque, sans-serif", size=17, color=ENCRE),
                                     x=0.02, xanchor="left", y=0.97, yref="container", yanchor="top"))
    fig.update_xaxes(automargin=True, gridcolor=GRILLE, zerolinecolor=CRAYON, linecolor=TEXTE,
                     tickfont=dict(color=TEXTE), title_font=dict(size=13, color=MUET))
    fig.update_yaxes(automargin=True, gridcolor=GRILLE, zerolinecolor=CRAYON, tickfont=dict(color=TEXTE),
                     title_font=dict(size=13, color=MUET))
    st.plotly_chart(fig, width="stretch", theme=None)
