"""Former, puis cibler — application de démonstration du projet de Machine Learning causal.

Lancer depuis la racine du dépôt :
    streamlit run app/app.py
"""
import streamlit as st

st.set_page_config(page_title="Former, puis cibler · ML causal", page_icon="🎯", layout="wide",
                   initial_sidebar_state="expanded")

import theme  # noqa: E402  (après set_page_config)

theme.appliquer_theme()

pages = {
    "Projet": [st.Page("vues/accueil.py", title="Accueil", icon=":material/home:", default=True)],
    "Partie A · Former": [st.Page("vues/partie_a.py", title="Le piège du biais de sélection", icon=":material/school:")],
    "Partie B · Cibler": [
        st.Page("vues/partie_b.py", title="L'A/B test e-mail", icon=":material/mail:"),
        st.Page("vues/ciblage.py", title="Ciblage et décision", icon=":material/target:"),
    ],
    "Comprendre": [st.Page("vues/methodes.py", title="Méthodes expliquées", icon=":material/menu_book:")],
}

with st.sidebar:
    st.markdown(
        "<div style='padding:6px 4px 14px'><div style='font-size:1.25rem;font-weight:800;color:#FFFFFF'>"
        "🎯 Former, puis cibler</div><div style='font-size:.85rem;color:#94A3B8;margin-top:2px'>"
        "Machine Learning causal</div></div>", unsafe_allow_html=True)

st.navigation(pages, position="sidebar").run()

with st.sidebar:
    st.markdown(
        "<div style='margin-top:18px;padding:14px;border-radius:14px;background:rgba(255,255,255,.05);"
        "border:1px solid rgba(255,255,255,.08);font-size:.82rem;line-height:1.5'>"
        "<b style='color:#FFFFFF'>Deux jeux de données publics</b><br>"
        "LaLonde / NSW (1976-77) et l'A/B test e-mail de Kevin Hillstrom (2008).<br><br>"
        "<a href='https://github.com/mkh-dev/causal-ml-uplift-modeling' target='_blank' "
        "style='color:#A5B4FC'>Code source sur GitHub →</a></div>", unsafe_allow_html=True)
