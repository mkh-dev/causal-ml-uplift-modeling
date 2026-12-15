import streamlit as st

import donnees_app as D
import theme as T

T.hero("Machine Learning causal · projet de groupe",
       "Former, puis cibler.",
       "Corréler n'est pas causer. Ce projet mesure l'effet réel de deux actions, une formation pour l'emploi "
       "et un e-mail promotionnel, puis transforme cet effet en décision chiffrée.",
       ["Inférence causale", "Score de propension", "AIPW doublement robuste", "Méta-apprenants",
        "Uplift modeling", "Courbe de Qini"])

# ----------------------------------------------------------------------------- chiffres clés calculés en direct
nsw, obs = D.lalonde()
hill = D.hillstrom()
ref = D.ecart_welch(nsw.loc[nsw.treat == 1, "re78"], nsw.loc[nsw.treat == 0, "re78"])
naif = D.ecart_welch(obs.loc[obs.treat == 1, "re78"], obs.loc[obs.treat == 0, "re78"])
femmes = D.ecart_welch(hill.loc[hill.segment == "Womens E-Mail", "visit"],
                       hill.loc[hill.segment == "No E-Mail", "visit"])

c1, c2, c3, c4 = st.columns(4)
with c1:
    T.kpi("Effet réel de la formation", T.fmt_dollars(ref["effet"], True),
          "essai randomisé, revenus 1978", "good")
with c2:
    T.kpi("Ce que dit la comparaison naïve", T.fmt_dollars(naif["effet"], True),
          "bénéficiaires vs population générale", "bad")
with c3:
    T.kpi("Effet de l'e-mail « Femmes »", f"{femmes['effet'] * 100:+.1f} pts".replace(".", ","),
          "sur le taux de visite du site", "indigo")
with c4:
    T.kpi("Observations analysées", f"{len(obs) + len(hill):,}".replace(",", " "),
          "16 177 personnes + 64 000 clients")

st.markdown("<br>", unsafe_allow_html=True)
T.encadre("<b>Le cœur du projet en une phrase.</b> La comparaison naïve dit que la formation <i>fait perdre</i> "
          f"{T.fmt_dollars(abs(naif['effet']))} de revenus ; l'essai randomisé montre qu'elle en fait gagner "
          f"{T.fmt_dollars(ref['effet'])}. Toute la différence vient du <b>biais de sélection</b> : "
          "les bénéficiaires étaient choisis parce qu'ils étaient en difficulté.", "info")

# ----------------------------------------------------------------------------- les deux parties
st.markdown("## Deux questions, deux décisions")
a, b = st.columns(2, gap="large")
with a:
    T.carte("Partie A · politique publique", "Le programme NSW a-t-il augmenté les revenus ?",
            "Essai randomisé de 445 personnes et 15 992 témoins de l'enquête CPS. On montre pourquoi la comparaison "
            "naïve se trompe de signe, puis comment le score de propension et l'AIPW retrouvent l'effet de l'essai.",
            T.BLEU)
    st.page_link("vues/partie_a.py", label="Explorer la partie A", icon=":material/arrow_forward:")
with b:
    T.carte("Partie B · marketing", "À qui envoyer l'e-mail promotionnel ?",
            "A/B test à trois bras sur 64 000 clients. On estime l'effet de l'e-mail pour chaque profil (uplift), "
            "on compare quatre méta-apprenants à une règle métier, puis on chiffre la meilleure politique d'envoi.",
            T.VERT)
    st.page_link("vues/partie_b.py", label="Explorer la partie B", icon=":material/arrow_forward:")

# ----------------------------------------------------------------------------- démarche
st.markdown("## La démarche")
g, d = st.columns([1.1, 1], gap="large")
with g:
    T.etapes([
        ("Mesurer la vérité terrain.", "L'essai randomisé NSW donne l'effet réel de la formation."),
        ("Tomber dans le piège.", "Comparer aux témoins de la population générale donne un effet très négatif."),
        ("Identifier.", "Un graphe causal (DAG) dit sur quelles variables ajuster, et sous quelle hypothèse."),
        ("Corriger.", "Score de propension, support commun, puis quatre estimateurs de l'effet sur les traités."),
        ("Vérifier.", "Un test placebo sur un revenu passé, que la formation ne peut pas avoir changé."),
        ("Cibler.", "Pour l'e-mail, estimer l'effet client par client et l'évaluer avec la courbe de Qini."),
        ("Décider.", "Envoyer seulement si le gain attendu dépasse le coût : 0,60 $ × uplift > 0,02 $."),
    ])
with d:
    T.encadre("<b>Pourquoi c'est difficile.</b> On n'observe jamais le même client <i>avec et sans</i> e-mail : "
              "l'effet individuel est invisible. Tout l'enjeu du ML causal est de l'estimer quand même, "
              "et de vérifier ces estimations sur des données randomisées.", "warn")
    T.encadre("<b>Codé à la main.</b> Aucune bibliothèque causale toute faite : chaque estimateur est écrit avec "
              "numpy, pandas et scikit-learn, et validé par des tests sur données simulées où l'effet vrai est connu.",
              "ok")

T.pied()
