import streamlit as st

import dessins as S
import donnees_app as D
import theme as T

t = T.t
nsw, obs = D.lalonde()
hill = D.hillstrom()
ref = D.ecart_welch(nsw.loc[nsw.treat == 1, "re78"], nsw.loc[nsw.treat == 0, "re78"])
naif = D.ecart_welch(obs.loc[obs.treat == 1, "re78"], obs.loc[obs.treat == 0, "re78"])
femmes = D.ecart_welch(hill.loc[hill.segment == "Womens E-Mail", "visit"], hill.loc[hill.segment == "No E-Mail", "visit"])

# ----------------------------------------------------------------------------- titre souligné au stylo rouge
titre = t("Former, puis cibler.", "Train, then target.")
intro = t("Deux questions de cause à effet, sur deux jeux de données publics : le programme de formation NSW a-t-il "
          "augmenté les revenus de ses bénéficiaires, et à quels clients faut-il envoyer un e-mail promotionnel ? "
          "Dans les deux cas, la comparaison directe donne une réponse fausse.",
          "Two cause-and-effect questions on two public datasets: did the NSW training programme raise its "
          "participants' earnings, and which customers should receive a promotional e-mail? In both cases, the "
          "direct comparison gives the wrong answer.")
st.markdown(f"""
<div class="titre-page" style="margin-bottom:.6rem">
  <div class="partie">{t("Projet de Machine Learning causal, groupe 5", "Causal Machine Learning project, group 5")}</div>
  <h1 style="font-size:clamp(2.8rem,7vw,5.2rem);position:relative;display:inline-block">{titre}
    <svg viewBox="0 0 600 30" preserveAspectRatio="none" style="position:absolute;left:0;bottom:-14px;width:100%;height:22px;overflow:visible">
      <path d="M4,18 C120,6 260,26 380,12 S560,10 596,16" fill="none" stroke="{T.ROUGE}" stroke-width="5" stroke-linecap="round"
        pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1;animation:souligne 1.1s .3s ease-out forwards"/>
    </svg></h1>
  <style>@keyframes souligne{{to{{stroke-dashoffset:0}}}}</style>
  <p style="margin-top:1.4rem">{intro}</p>
</div>""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------- l'animation du tirage au sort
st.markdown(t("## Le biais de sélection, en une animation", "## Selection bias, in one animation"))
st.markdown(t("En 1976, l'accès au programme NSW a été **tiré au sort** entre 445 candidats. Chaque point ci-dessous est "
              "l'une de ces personnes, placée à la hauteur de son vrai revenu de 1978. Regardez ce qui se passe quand on "
              "compare ensuite les bénéficiaires à la population générale.",
              "In 1976, access to the NSW programme was **randomly assigned** among 445 applicants. Each dot below is "
              "one of them, placed at the height of their actual 1978 earnings. Watch what happens when the participants "
              "are then compared with the general population."))
S.anim_tirage(nsw.loc[nsw.treat == 1, "re78"].values, nsw.loc[nsw.treat == 0, "re78"].values,
              obs.loc[obs.treat == 0, "re78"].values,
              {"t": float(nsw.loc[nsw.treat == 1, "re78"].mean()), "c": float(nsw.loc[nsw.treat == 0, "re78"].mean()),
               "p": float(obs.loc[obs.treat == 0, "re78"].mean())})
st.caption(t("Revenus en dollars de 1982, plafonnés à 32 000 $ pour l'affichage. Les moyennes sont calculées sur toutes "
             "les données.", "Earnings in 1982 dollars, capped at $32,000 for display. Means use all the data.")
           .replace("$", "\\$"))

T.chiffres([(T.fmt_dollars(ref["effet"], True),
             t("de revenu grâce à la formation, mesuré par l'essai randomisé",
               "in earnings thanks to the programme, measured by the randomised experiment"),
             t("IC 95 % : ", "95% CI: ") + f"{T.fmt_dollars(ref['bas'])} {t('à', 'to')} {T.fmt_dollars(ref['haut'])}"),
            (T.fmt_dollars(naif["effet"], True),
             t("si l'on compare naïvement les bénéficiaires à la population",
               "when participants are naively compared with the population"),
             t("faux : c'est le biais de sélection", "wrong: that is selection bias")),
            (T.nombre(femmes["effet"] * 100, 1, True) + t(" points", " points"),
             t("de visites sur le site grâce à l'e-mail « Femmes »", "in site visits thanks to the “Women” e-mail"),
             t("sur 64 000 clients tirés au sort", "among 64,000 randomised customers"))],
           [T.STABILO_VERT, T.STABILO_ROSE, T.STABILO])

# ----------------------------------------------------------------------------- les deux études
st.markdown(t("## Les deux études", "## The two studies"))
g, d = st.columns(2, gap="large")
with g:
    S.illus_tirage()
    st.markdown(t("### Le programme NSW a-t-il augmenté les revenus ?", "### Did the NSW programme raise earnings?"))
    st.markdown(t("Un essai randomisé donne la vraie réponse. On fait ensuite comme s'il n'existait pas, pour voir si le "
                  "score de propension et l'AIPW la retrouvent à partir de simples données d'enquête.",
                  "A randomised experiment gives the true answer. We then pretend it does not exist, to check whether the "
                  "propensity score and AIPW recover it from plain survey data."))
    st.page_link("vues/partie_a.py", label=t("Ouvrir la partie A", "Open part A"), icon=":material/menu_book:")
with d:
    S.illus_courrier()
    st.markdown(t("### À qui envoyer l'e-mail promotionnel ?", "### Who should receive the promotional e-mail?"))
    st.markdown(t("Un A/B test à trois bras sur 64 000 clients. On estime l'effet de l'e-mail pour chaque profil, puis on "
                  "décide qui doit le recevoir pour que le gain dépasse le coût.",
                  "A three-arm A/B test on 64,000 customers. We estimate the e-mail's effect for each profile, then "
                  "decide who should receive it so that the gain exceeds the cost."))
    st.page_link("vues/partie_b.py", label=t("Ouvrir la partie B", "Open part B"), icon=":material/mail:")

# ----------------------------------------------------------------------------- démarche
st.markdown(t("## Démarche", "## Approach"))
g, d = st.columns([1.15, 1], gap="large")
with g:
    T.etapes([(t("Mesurer la vérité.", "Measure the truth."),
               t("L'essai randomisé donne l'effet réel de la formation.",
                 "The randomised experiment gives the programme's true effect.")),
              (t("Tomber dans le piège.", "Fall into the trap."),
               t("Comparer à la population générale donne un effet très négatif.",
                 "Comparing with the general population gives a strongly negative effect.")),
              (t("Identifier.", "Identify."),
               t("Un graphe causal dit sur quoi ajuster, et sous quelle hypothèse.",
                 "A causal graph tells what to adjust for, and under which assumption.")),
              (t("Corriger.", "Correct."),
               t("Score de propension, support commun, quatre estimateurs de l'effet.",
                 "Propensity score, common support, four effect estimators.")),
              (t("Vérifier.", "Check."),
               t("Un test placebo sur un revenu que la formation ne peut pas avoir changé.",
                 "A placebo test on earnings the programme cannot have changed.")),
              (t("Cibler.", "Target."),
               t("Estimer l'effet de l'e-mail client par client, l'évaluer avec la courbe de Qini.",
                 "Estimate the e-mail's effect customer by customer, evaluate it with the Qini curve.")),
              (t("Décider.", "Decide."),
               t("Envoyer seulement si 0,60 $ × uplift dépasse le coût de 0,02 $.",
                 "Send only if $0.60 × uplift exceeds the $0.02 cost."))])
with d:
    S.illus_deux_mondes()
    T.note(t("Le problème fondamental : on n'observe jamais la même personne avec et sans traitement. L'effet individuel "
             "est invisible, on estime donc des effets moyens (ATT) ou conditionnels (uplift).",
             "The fundamental problem: we never observe the same person with and without treatment. The individual "
             "effect is invisible, so we estimate average (ATT) or conditional (uplift) effects."))

# ----------------------------------------------------------------------------- organisation
st.markdown(t("## Organisation du travail", "## Who did what"))
st.markdown(t("Chaque estimateur est codé à la main dans `projet_causal.py` (numpy, pandas, scikit-learn, sans bibliothèque "
              "causale) et validé par des tests sur données simulées dont l'effet vrai est connu.",
              "Every estimator is hand-coded in `projet_causal.py` (numpy, pandas, scikit-learn, no causal library) and "
              "validated by tests on simulated data whose true effect is known."))
T.tableau(["", t("Partie", "Part"), t("Étapes", "Steps"), t("Questions", "Questions")], [
    [t("Membre 1", "Member 1"), t("Référence expérimentale, comparaison naïve", "Experimental benchmark, naive comparison"), "0–2", "Q1, Q2"],
    [t("Membre 2", "Member 2"), t("Graphe causal, score de propension, recouvrement", "Causal graph, propensity score, overlap"), "3, 4", "Q3, Q4"],
    [t("Membre 3", "Member 3"), t("Estimateurs de l'ATT, bootstrap, test placebo", "ATT estimators, bootstrap, placebo test"), "5, 6", "Q5, Q6"],
    [t("Membre 4", "Member 4"), t("A/B test, CUPED, méta-apprenants", "A/B test, CUPED, meta-learners"), "7, 8", "Q7, Q8"],
    [t("Membre 5", "Member 5"), t("Courbe de Qini, calibration, politique d'envoi, synthèse", "Qini curve, calibration, targeting policy, summary"), "9", "Q9"],
])
st.caption(t("Données : essai NSW et témoins CPS de LaLonde (1986), sous-échantillon de Dehejia et Wahba (1999), via le "
             "paquet causaldata ; A/B test e-mail de Kevin Hillstrom, MineThatData (2008).",
             "Data: LaLonde (1986) NSW experiment and CPS controls, Dehejia and Wahba (1999) subsample, via the "
             "causaldata package; Kevin Hillstrom's e-mail A/B test, MineThatData (2008)."))

T.pied()
