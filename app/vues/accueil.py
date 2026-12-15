import pandas as pd
import streamlit as st

import dessins as S
import donnees_app as D
import theme as T

nsw, obs = D.lalonde()
hill = D.hillstrom()
ref = D.ecart_welch(nsw.loc[nsw.treat == 1, "re78"], nsw.loc[nsw.treat == 0, "re78"])
naif = D.ecart_welch(obs.loc[obs.treat == 1, "re78"], obs.loc[obs.treat == 0, "re78"])
femmes = D.ecart_welch(hill.loc[hill.segment == "Womens E-Mail", "visit"], hill.loc[hill.segment == "No E-Mail", "visit"])

# ----------------------------------------------------------------------------- titre souligné au stylo rouge
st.markdown(f"""
<div class="titre-page" style="margin-bottom:.6rem">
  <div class="partie">Projet de Machine Learning causal, groupe 5</div>
  <h1 style="font-size:clamp(2.8rem,7vw,5.2rem);position:relative;display:inline-block">Former, puis cibler.
    <svg viewBox="0 0 600 30" preserveAspectRatio="none" style="position:absolute;left:0;bottom:-14px;width:100%;height:22px;overflow:visible">
      <path d="M4,18 C120,6 260,26 380,12 S560,10 596,16" fill="none" stroke="{T.ROUGE}" stroke-width="5" stroke-linecap="round"
        pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1;animation:souligne 1.1s .3s ease-out forwards"/>
    </svg></h1>
  <style>@keyframes souligne{{to{{stroke-dashoffset:0}}}}</style>
  <p style="margin-top:1.4rem">Deux questions de cause à effet, sur deux jeux de données publics : le programme de formation NSW
  a-t-il augmenté les revenus de ses bénéficiaires, et à quels clients faut-il envoyer un e-mail promotionnel ? Dans les deux cas,
  la comparaison directe donne une réponse fausse.</p>
</div>""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------- l'animation du tirage au sort
st.markdown("## Le biais de sélection, en une animation")
st.markdown("En 1976, l'accès au programme NSW a été **tiré au sort** entre 445 candidats. Chaque point ci-dessous est l'une "
            "de ces personnes, placée à la hauteur de son vrai revenu de 1978. Regardez ce qui se passe quand on compare "
            "ensuite les bénéficiaires à la population générale.")
S.anim_tirage(nsw.loc[nsw.treat == 1, "re78"].values, nsw.loc[nsw.treat == 0, "re78"].values,
              obs.loc[obs.treat == 0, "re78"].values,
              {"t": float(nsw.loc[nsw.treat == 1, "re78"].mean()), "c": float(nsw.loc[nsw.treat == 0, "re78"].mean()),
               "p": float(obs.loc[obs.treat == 0, "re78"].mean())})
st.caption("Revenus en dollars de 1982, plafonnés à 32 000 $ pour l'affichage. Les moyennes sont calculées sur toutes les données.")

T.chiffres([(T.fmt_dollars(ref["effet"], True), "de revenu grâce à la formation, mesuré par l'essai randomisé",
             f"IC 95 % : {T.fmt_dollars(ref['bas'])} à {T.fmt_dollars(ref['haut'])}"),
            (T.fmt_dollars(naif["effet"], True), "si l'on compare naïvement les bénéficiaires à la population",
             "faux : c'est le biais de sélection"),
            (f"{femmes['effet'] * 100:+.1f} points".replace(".", ","), "de visites sur le site grâce à l'e-mail « Femmes »",
             "sur 64 000 clients tirés au sort")],
           [T.STABILO_VERT, T.STABILO_ROSE, T.STABILO])

# ----------------------------------------------------------------------------- les deux enquêtes
st.markdown("## Les deux études")
g, d = st.columns(2, gap="large")
with g:
    S.illus_tirage()
    st.markdown("### Le programme NSW a-t-il augmenté les revenus ?")
    st.markdown("Un essai randomisé donne la vraie réponse. On fait ensuite comme s'il n'existait pas, pour voir si le score "
                "de propension et l'AIPW la retrouvent à partir de simples données d'enquête.")
    st.page_link("vues/partie_a.py", label="Ouvrir la partie A", icon=":material/menu_book:")
with d:
    S.illus_courrier()
    st.markdown("### À qui envoyer l'e-mail promotionnel ?")
    st.markdown("Un A/B test à trois bras sur 64 000 clients. On estime l'effet de l'e-mail pour chaque profil, puis on "
                "décide qui doit le recevoir pour que le gain dépasse le coût.")
    st.page_link("vues/partie_b.py", label="Ouvrir la partie B", icon=":material/mail:")

# ----------------------------------------------------------------------------- le fil de l'enquête
st.markdown("## Démarche")
g, d = st.columns([1.15, 1], gap="large")
with g:
    T.etapes([("Mesurer la vérité.", "L'essai randomisé donne l'effet réel de la formation."),
              ("Tomber dans le piège.", "Comparer à la population générale donne un effet très négatif."),
              ("Identifier.", "Un graphe causal dit sur quoi ajuster, et sous quelle hypothèse."),
              ("Corriger.", "Score de propension, support commun, quatre estimateurs de l'effet."),
              ("Vérifier.", "Un test placebo sur un revenu que la formation ne peut pas avoir changé."),
              ("Cibler.", "Estimer l'effet de l'e-mail client par client, l'évaluer avec la courbe de Qini."),
              ("Décider.", "Envoyer seulement si 0,60 $ × uplift dépasse le coût de 0,02 $.")])
with d:
    S.illus_deux_mondes()
    T.note("Le problème fondamental : on n'observe jamais la même personne avec et sans traitement. "
           "L'effet individuel est invisible, on estime donc des effets moyens (ATT) ou conditionnels (uplift).")

# ----------------------------------------------------------------------------- organisation
st.markdown("## Organisation du travail")
st.markdown("Chaque estimateur est codé à la main dans `projet_causal.py` (numpy, pandas, scikit-learn, sans bibliothèque "
            "causale) et validé par des tests sur données simulées dont l'effet vrai est connu.")
roles = pd.DataFrame([
    ("Membre 1", "Référence expérimentale, comparaison naïve", "0 à 2", "Q1, Q2"),
    ("Membre 2", "Graphe causal, score de propension, recouvrement", "3, 4", "Q3, Q4"),
    ("Membre 3", "Estimateurs de l'ATT, bootstrap, test placebo", "5, 6", "Q5, Q6"),
    ("Membre 4", "A/B test, CUPED, méta-apprenants", "7, 8", "Q7, Q8"),
    ("Membre 5", "Courbe de Qini, calibration, politique d'envoi, synthèse", "9", "Q9"),
], columns=["", "Partie", "Étapes", "Questions"])
st.dataframe(roles, hide_index=True, width="stretch")
st.caption("Données : essai NSW et témoins CPS de LaLonde (1986), sous-échantillon de Dehejia et Wahba (1999), via le paquet "
           "causaldata ; A/B test e-mail de Kevin Hillstrom, MineThatData (2008).")

T.pied()
