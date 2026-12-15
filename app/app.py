"""Former, puis cibler : le cahier d'enquête causale du projet de Machine Learning causal.

Lancer depuis la racine du dépôt :
    streamlit run app/app.py
"""
import streamlit as st

st.set_page_config(page_title="Former, puis cibler", page_icon="📓", layout="wide", initial_sidebar_state="expanded")

import theme  # noqa: E402  (après set_page_config)

theme.appliquer_theme()

pages = {
    "": [st.Page("vues/accueil.py", title="Le cahier", icon=":material/auto_stories:", default=True)],
    "Partie A : former": [st.Page("vues/partie_a.py", title="Le piège du biais de sélection", icon=":material/school:")],
    "Partie B : cibler": [
        st.Page("vues/partie_b.py", title="L'A/B test e-mail", icon=":material/mail:"),
        st.Page("vues/ciblage.py", title="Qui doit recevoir l'e-mail ?", icon=":material/outgoing_mail:"),
    ],
    "Réviser": [st.Page("vues/methodes.py", title="Les fiches de révision", icon=":material/style:")],
}

with st.sidebar:
    st.markdown('<div class="etiquette"><div class="l1">Cahier d\'enquête causale</div>'
                '<div class="l2">Projet de ML causal, groupe 5</div></div>', unsafe_allow_html=True)

st.navigation(pages, position="sidebar").run()

with st.sidebar:
    st.markdown("<div style='margin-top:22px;font-size:.84rem;line-height:1.55;opacity:.9'>"
                "Données : l'essai NSW de LaLonde (1976-77) et l'A/B test e-mail de Kevin Hillstrom (2008).<br><br>"
                "<a href='https://github.com/mkh-dev/causal-ml-uplift-modeling' target='_blank' "
                "style='color:#FFE45E'>Voir le code sur GitHub</a></div>", unsafe_allow_html=True)
