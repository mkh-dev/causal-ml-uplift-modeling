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
  <div class="partie">Projet de Machine Learning causal</div>
  <h1 style="font-size:clamp(2.8rem,7vw,5.2rem);position:relative;display:inline-block">Former, puis cibler.
    <svg viewBox="0 0 600 30" preserveAspectRatio="none" style="position:absolute;left:0;bottom:-14px;width:100%;height:22px;overflow:visible">
      <path d="M4,18 C120,6 260,26 380,12 S560,10 596,16" fill="none" stroke="{T.ROUGE}" stroke-width="5" stroke-linecap="round"
        pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1;animation:souligne 1.1s .3s ease-out forwards"/>
    </svg></h1>
  <style>@keyframes souligne{{to{{stroke-dashoffset:0}}}}</style>
  <p style="margin-top:1.4rem">Une formation pour l'emploi a-t-elle vraiment augmenté les revenus ? À qui envoyer un e-mail
  promotionnel pour qu'il rapporte ? Deux questions de cause à effet, sur de vraies données, où la réponse évidente est fausse.</p>
</div>""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------- l'animation du tirage au sort
st.markdown("## Ce que montre un tirage au sort")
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
st.markdown("## Deux enquêtes dans ce cahier")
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
st.markdown("## Le fil de l'enquête")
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
    T.postit("Pourquoi c'est difficile",
             "On ne voit jamais la même personne <i>avec et sans</i> formation, ni le même client <i>avec et sans</i> e-mail. "
             "L'effet individuel est invisible : tout l'art est de l'estimer quand même, et de le vérifier.")
    T.postit("Fait main",
             "Aucune bibliothèque causale toute faite. Chaque estimateur est codé avec numpy, pandas et scikit-learn, et "
             "testé sur des données simulées dont on connaît l'effet vrai.", bleu=True)

T.pied()
