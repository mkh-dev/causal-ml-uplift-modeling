"""Former, puis cibler : application de présentation du projet de Machine Learning causal.

Lancer depuis la racine du dépôt :
    streamlit run app/app.py
"""
import streamlit as st

st.set_page_config(page_title="Former, puis cibler", page_icon="📓", layout="wide", initial_sidebar_state="expanded")

import theme as T  # noqa: E402  (après set_page_config)

# valeurs par défaut (et retour à la valeur par défaut si l'option active est désélectionnée)
for cle, defaut in (("langue", "fr"), ("mode", "clair")):
    if st.session_state.get(cle) is None:
        st.session_state[cle] = defaut
T.appliquer_theme(st.session_state["mode"], st.session_state["langue"])
t = T.t

pages = {
    "": [st.Page("vues/accueil.py", title=t("Présentation du projet", "Project overview"),
                 icon=":material/auto_stories:", default=True)],
    t("Partie A : former", "Part A: training"): [
        st.Page("vues/partie_a.py", title=t("Le piège du biais de sélection", "The selection bias trap"),
                icon=":material/school:")],
    t("Partie B : cibler", "Part B: targeting"): [
        st.Page("vues/partie_b.py", title=t("L'A/B test e-mail", "The e-mail A/B test"), icon=":material/mail:"),
        st.Page("vues/ciblage.py", title=t("Qui doit recevoir l'e-mail ?", "Who should get the e-mail?"),
                icon=":material/outgoing_mail:"),
    ],
}

with st.sidebar:
    st.markdown(f'<div class="etiquette"><div class="l1">{t("Former, puis cibler", "Train, then target")}</div>'
                f'<div class="l2">{t("Projet de Machine Learning causal, groupe 5", "Causal Machine Learning project, group 5")}</div></div>',
                unsafe_allow_html=True)

st.navigation(pages, position="sidebar").run()

with st.sidebar:
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.segmented_control(t("Langue", "Language"), ["fr", "en"], key="langue",
                         format_func={"fr": "Français", "en": "English"}.get)
    st.segmented_control(t("Affichage", "Display"), ["clair", "sombre"], key="mode",
                         format_func={"clair": t("☀ Clair", "☀ Light"), "sombre": t("☾ Sombre", "☾ Dark")}.get)
    st.markdown(f"<div style='margin-top:18px;font-size:.84rem;line-height:1.55'>"
                f"{t('Données : l’essai NSW de LaLonde (1976-77) et l’A/B test e-mail de Kevin Hillstrom (2008).', 'Data: the LaLonde NSW experiment (1976-77) and Kevin Hillstrom’s e-mail A/B test (2008).')}<br><br>"
                f"<a href='https://github.com/mkh-dev/causal-ml-uplift-modeling' target='_blank'>"
                f"{t('Voir le code sur GitHub', 'View the code on GitHub')}</a></div>", unsafe_allow_html=True)
