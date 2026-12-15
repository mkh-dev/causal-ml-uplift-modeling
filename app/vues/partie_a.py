import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import dessins as S
import donnees_app as D
import theme as T

t = T.t
cp = D.cp
nsw, obs = D.lalonde()
ref = D.ecart_welch(nsw.loc[nsw.treat == 1, "re78"], nsw.loc[nsw.treat == 0, "re78"])
naif = D.ecart_welch(obs.loc[obs.treat == 1, "re78"], obs.loc[obs.treat == 0, "re78"])
biais = naif["effet"] - ref["effet"]
IC = t("IC 95 % : ", "95% CI: ")
A = t("à", "to")

T.titre_page(t("Partie A. Former", "Part A. Training"),
             t("Le piège du biais de sélection", "The selection bias trap"),
             t("Le National Supported Work (1976-77) offrait un emploi encadré à des personnes très éloignées du travail. "
               "On connaît son effet grâce au tirage au sort. Que se passe-t-il si l'on fait comme si on ne l'avait pas ?",
               "The National Supported Work programme (1976-77) offered supervised jobs to people far from employment. "
               "Its effect is known thanks to random assignment. What happens if we pretend we did not have it?"))

T.chiffres([(T.fmt_dollars(ref["effet"], True),
             t("effet réel sur le revenu 1978 (essai randomisé)", "true effect on 1978 earnings (randomised experiment)"),
             f"{IC}{T.fmt_dollars(ref['bas'])} {A} {T.fmt_dollars(ref['haut'])}"),
            (T.fmt_dollars(naif["effet"], True),
             t("comparaison naïve avec la population générale (CPS)", "naive comparison with the general population (CPS)"), ""),
            (T.fmt_dollars(biais, True), t("biais de sélection : l'écart entre les deux", "selection bias: the gap between the two"),
             t("c'est lui qu'il faut corriger", "this is what must be corrected"))],
           [T.STABILO_VERT, T.STABILO_ROSE, T.STABILO])

onglets = st.tabs([t("Deux populations", "Two populations"), t("Naïf = effet + biais", "Naive = effect + bias"),
                   t("Le graphe causal", "The causal graph"), t("Corriger le biais", "Correcting the bias"),
                   t("Test placebo", "Placebo test")])

# ============================================================================= deux populations
with onglets[0]:
    st.markdown(t("## Les bénéficiaires ne ressemblent pas à la population", "## Participants do not look like the population"))
    TRAITES, TEMOINS, POP = (t("Traités NSW", "NSW treated"), t("Témoins NSW (tirés au sort)", "NSW controls (randomised)"),
                             t("Population CPS", "CPS population"))
    groupes = {TRAITES: nsw[nsw.treat == 1], TEMOINS: nsw[nsw.treat == 0], POP: obs[obs.treat == 0]}
    couleurs = {TRAITES: T.ENCRE, TEMOINS: T.ENCRE_PALE, POP: T.ROUGE}
    g, d = st.columns([1.3, 1], gap="large")
    with g:
        noms_var = {"re75": t("Revenu 1975", "1975 earnings"), "re74": t("Revenu 1974", "1974 earnings"),
                    "re78": t("Revenu 1978", "1978 earnings"), "age": t("Âge", "Age"), "educ": t("Années d'études", "Years of schooling")}
        var = st.segmented_control(t("Variable comparée", "Variable"), list(noms_var), default="re75",
                                   format_func=noms_var.get) or "re75"
        fig = go.Figure()
        for nom in [POP, TRAITES]:
            fig.add_trace(go.Histogram(x=groupes[nom][var], name=nom, histnorm="percent", opacity=.62,
                                       marker_color=couleurs[nom], nbinsx=40))
        fig.update_layout(barmode="overlay", height=400, title=t("Distribution comparée", "Compared distribution"),
                          xaxis_title=t("$ de 1982", "1982 dollars") if var.startswith("re") else None,
                          yaxis_title=t("% du groupe", "% of group"))
        if var == "re75":
            part0 = groupes[TRAITES]["u75"].mean() * 100
            T.note_graphique(fig, 300, part0 * .9, t(f"{part0:.0f} % des bénéficiaires<br>ne gagnaient rien",
                                                     f"{part0:.0f}% of participants<br>earned nothing"), ax=90, ay=10)
        T.graphique(fig)
    with d:
        parts = {t("Sans revenu en 1975", "No earnings in 1975"): "u75", t("Sans diplôme", "No degree"): "nodegree",
                 t("Marié(e)", "Married"): "marr"}
        fig2 = go.Figure()
        for nom in groupes:
            fig2.add_trace(go.Bar(x=list(parts), y=[groupes[nom][c].mean() * 100 for c in parts.values()], name=nom,
                                  marker_color=couleurs[nom], hovertemplate="%{y:.0f} %<extra>" + nom + "</extra>"))
        fig2.update_layout(barmode="group", height=400, title=t("Profils, en % du groupe", "Profiles, % of group"),
                           yaxis_title="%")
        T.graphique(fig2)
    T.postit(t("À retenir", "Key point"),
             t("Les témoins tirés au sort ressemblent aux traités : c'est tout l'intérêt du tirage au sort. La population "
               "générale, elle, gagnait beaucoup plus <i>avant</i> le programme. Comparer les deux, c'est comparer des "
               "personnes qui ne se ressemblent pas.",
               "The randomised controls look like the treated: that is the whole point of random assignment. The general "
               "population, however, earned far more <i>before</i> the programme. Comparing the two means comparing people "
               "who are not alike."), large=True)

# ============================================================================= décomposition
with onglets[1]:
    st.markdown(t("## Naïf = effet + biais", "## Naive = effect + bias"))
    g, d = st.columns([1.3, 1], gap="large")
    with g:
        etiquettes = [t("Effet réel (essai)", "True effect (experiment)"), t("Biais de sélection", "Selection bias"),
                      t("Comparaison naïve", "Naive comparison")]
        fig = go.Figure(go.Waterfall(
            x=etiquettes, measure=["absolute", "relative", "total"], y=[ref["effet"], biais, 0],
            text=[T.fmt_dollars(ref["effet"], True), T.fmt_dollars(biais, True), T.fmt_dollars(naif["effet"], True)],
            textposition="outside", textfont=dict(family="Bricolage Grotesque", size=16, color=T.TEXTE),
            connector=dict(line=dict(color=T.CRAYON, dash="dot")),
            increasing=dict(marker=dict(color=T.STABILO_VERT, line=dict(color=T.ENCRE, width=2))),
            decreasing=dict(marker=dict(color=T.STABILO_ROSE, line=dict(color=T.ROUGE, width=2))),
            totals=dict(marker=dict(color=T.CARTE, line=dict(color=T.ROUGE, width=2.5)))))
        fig.update_layout(height=440, title=t("Décomposition du revenu 1978 ($)", "Breakdown of 1978 earnings ($)"),
                          showlegend=False, yaxis=dict(range=[min(naif["effet"], biais) * 1.3, ref["effet"] * 3]))
        T.note_graphique(fig, etiquettes[1], biais * .55, t("l'écart existait<br>avant le programme",
                                                           "the gap existed<br>before the programme"), ax=110, ay=-20, rouge=True)
        T.graphique(fig)
    with d:
        st.latex(r"\underbrace{E[Y\mid T=1]-E[Y\mid T=0]}_{\text{" + t("naïf", "naive") + r"}}"
                 r"=\underbrace{E[Y(1)-Y(0)\mid T=1]}_{\text{ATT}}"
                 r"+\underbrace{E[Y(0)\mid T=1]-E[Y(0)\mid T=0]}_{\text{" + t("biais", "bias") + r"}}")
        T.note(t(f"Le biais vaut {T.fmt_dollars(biais, True)} : sans programme, les bénéficiaires auraient gagné bien "
                 "moins que la population générale.",
                 f"The bias is {T.fmt_dollars(biais, True)}: without the programme, participants would have earned far "
                 "less than the general population."), rouge=True)
        T.postit(t("Pourquoi l'essai y échappe", "Why the experiment avoids it"),
                 t("Le tirage au sort rend traités et témoins comparables en moyenne, même sur ce qu'on n'observe pas : "
                   "motivation, santé, réseau. Le biais disparaît, la différence de moyennes donne l'effet.",
                   "Random assignment makes treated and controls comparable on average, even on what we do not observe: "
                   "motivation, health, network. The bias vanishes and the difference in means gives the effect."), bleu=True)

# ============================================================================= DAG
with onglets[2]:
    st.markdown(t("## Sur quoi faut-il ajuster ?", "## What should we adjust for?"))
    S.illus_dag()
    g, d = st.columns(2, gap="large")
    with g:
        st.markdown(t("**Les chemins par la porte de derrière** relient le programme au revenu sans passer par l'effet "
                      "du programme. Ils fabriquent de la corrélation sans causalité :",
                      "**Backdoor paths** connect the programme to earnings without going through the programme's effect. "
                      "They create correlation without causation:"))
        st.markdown(t("- programme ← démographie → revenu 78\n- programme ← revenus 74-75 → revenu 78\n"
                      "- programme ← motivation → revenu 78 (motivation **non observée**)",
                      "- programme ← demographics → 1978 earnings\n- programme ← 1974-75 earnings → 1978 earnings\n"
                      "- programme ← motivation → 1978 earnings (motivation **unobserved**)"))
    with d:
        T.postit(t("La stratégie", "The strategy"),
                 t("Ajuster sur la démographie et les revenus passés bloque les chemins observés. Il faut en plus supposer "
                   "que la motivation n'agit qu'<i>à travers</i> ces variables : c'est l'hypothèse d'ignorabilité, "
                   "qu'aucune donnée ne peut prouver.",
                   "Adjusting for demographics and past earnings blocks the observed paths. We must also assume that "
                   "motivation acts only <i>through</i> these variables: this is the ignorability assumption, which no "
                   "data can prove."))
        T.note(t("Ne jamais ajuster sur une variable mesurée après le début du programme (revenu 78, emploi trouvé en "
                 "1977) : c'est un médiateur, pas un facteur de confusion.",
                 "Never adjust for a variable measured after the programme started (1978 earnings, job found in 1977): "
                 "it is a mediator, not a confounder."), rouge=True)

# ============================================================================= correction
FONCTIONS_A = ["score_propension", "restreindre_support", "att_regression", "att_ipw", "att_appariement", "att_aipw"]


@st.cache_data(show_spinner=False)
def estimations(df: pd.DataFrame, y: str, cov: tuple, n_boot: int) -> pd.DataFrame:
    lignes = []
    for est, nom in [("regression", "g-computation"), ("ipw", "IPW"), ("appariement", "matching"), ("aipw", "AIPW")]:
        eff = cp.pipeline_att(df, est, y=y, covariables=list(cov))
        try:
            bas, haut = cp.bootstrap(df, est, n_boot=n_boot, seed=0, y=y, covariables=list(cov))
        except NotImplementedError:
            bas, haut = np.nan, np.nan
        lignes.append({"Estimateur": nom, "Effet": eff, "Bas": bas, "Haut": haut})
    return pd.DataFrame(lignes)


def noms_estimateurs(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(Estimateur=df.Estimateur.replace({"matching": t("Appariement", "Matching")}))


def forest(lignes: pd.DataFrame, cible: float, titre: str, couleurs: list[str], note: str) -> go.Figure:
    fig = go.Figure(go.Scatter(
        x=lignes.Effet, y=lignes.Estimateur, mode="markers",
        marker=dict(size=15, color=couleurs, line=dict(color=T.CARTE, width=2), symbol="diamond"),
        error_x=dict(type="data", symmetric=False, array=lignes.Haut - lignes.Effet,
                     arrayminus=lignes.Effet - lignes.Bas, color=T.GRAPHITE, thickness=2, width=6),
        hovertemplate="%{y} : %{x:,.0f} $<extra></extra>"))
    fig.add_vline(x=cible, line=dict(color=T.VERT, width=2.5, dash="dash"))
    fig.add_annotation(x=cible, y=1.02, yref="paper", text=note, showarrow=False, yanchor="bottom",
                       font=dict(family="Caveat", size=21, color=T.VERT))
    fig.update_layout(height=430, title=titre, yaxis=dict(autorange="reversed"),
                      xaxis_title=t("$ de 1982", "1982 dollars"), margin=dict(t=100))
    return fig


with onglets[3]:
    st.markdown(t("## Retrouver l'effet sans le tirage au sort", "## Recovering the effect without random assignment"))
    manque = D.manquantes(FONCTIONS_A)
    if manque:
        T.en_attente(t("Section en cours de réalisation (membres 2 et 3)", "Section in progress (members 2 and 3)"),
                     t("Cette section affichera le recouvrement du score de propension, puis les quatre estimateurs de "
                       "l'ATT avec leurs intervalles bootstrap, comparés à l'essai.",
                       "This section will show propensity-score overlap, then the four ATT estimators with their "
                       "bootstrap intervals, compared with the experiment."), manque)
        T.etapes([(t("Score de propension.", "Propensity score."),
                   t("Probabilité d'être traité, sachant ses caractéristiques.", "Probability of treatment given one's characteristics.")),
                  (t("Support commun.", "Common support."),
                   t("Ne garder que les témoins qui ressemblent à un traité.", "Keep only controls that resemble a treated unit.")),
                  (t("Quatre estimateurs.", "Four estimators."),
                   t("g-computation, IPW, appariement et AIPW.", "g-computation, IPW, matching and AIPW.")),
                  (t("Bootstrap.", "Bootstrap."),
                   t("Des intervalles qui tiennent compte de l'estimation du score.",
                     "Intervals that account for estimating the score."))])
    else:
        n_boot = st.select_slider(t("Répliques bootstrap", "Bootstrap replicates"), [20, 50, 100, 200], value=50)
        X = cp.matrice_ps(obs)
        ps = cp.score_propension(X, obs.treat.values)
        g, d = st.columns([1, 1.25], gap="large")
        with g:
            lg = np.log(ps / (1 - ps))
            fig = go.Figure()
            fig.add_trace(go.Histogram(x=lg[obs.treat == 0], name=t("Population CPS", "CPS population"),
                                       histnorm="percent", marker_color=T.ROUGE, opacity=.55, nbinsx=50))
            fig.add_trace(go.Histogram(x=lg[obs.treat == 1], name=t("Traités NSW", "NSW treated"), histnorm="percent",
                                       marker_color=T.ENCRE, opacity=.65, nbinsx=30))
            fig.update_layout(barmode="overlay", height=430, title=t("Recouvrement du score (logit)", "Score overlap (logit)"),
                              xaxis_title=t("logit du score de propension", "propensity score logit"),
                              yaxis_title=t("% du groupe", "% of group"))
            T.graphique(fig)
            obs_s, ps_s = cp.restreindre_support(obs, ps)
            w = cp.poids_att(obs_s.treat.values, ps_s)
            gardes, total = int((obs_s.treat == 0).sum()), int((obs.treat == 0).sum())
            neff = cp.taille_effective(w[obs_s.treat.values == 0])
            T.note(t(f"{T.nombre(gardes)} témoins sur {T.nombre(total)} ressemblent à un traité, soit une taille effective "
                     f"de {T.nombre(neff)}.",
                     f"{T.nombre(gardes)} of {T.nombre(total)} controls resemble a treated unit, an effective sample size "
                     f"of {T.nombre(neff)}."))
        with d:
            with st.spinner(t("Estimation de l'ATT et des intervalles bootstrap…", "Estimating the ATT and bootstrap intervals…")):
                res = noms_estimateurs(estimations(obs, "re78", tuple(cp.COVARIABLES), n_boot))
            lignes = pd.concat([pd.DataFrame([{"Estimateur": t("Naïf", "Naive"), "Effet": naif["effet"],
                                               "Bas": naif["bas"], "Haut": naif["haut"]}]), res,
                                pd.DataFrame([{"Estimateur": t("Essai randomisé", "Randomised experiment"),
                                               "Effet": ref["effet"], "Bas": ref["bas"], "Haut": ref["haut"]}])])
            T.graphique(forest(lignes, ref["effet"], t("Effet du programme (ATT, $)", "Programme effect (ATT, $)"),
                               [T.ROUGE] + [T.ENCRE] * len(res) + [T.VERT], t("l'essai", "the experiment")))
        T.postit(t("Comment lire", "How to read it"),
                 t("Un estimateur convainc si son losange tombe près de la ligne verte et si son intervalle la contient. "
                   "L'AIPW reste juste si le modèle du revenu <i>ou</i> celui du score est bon.",
                   "An estimator is convincing if its diamond falls near the green line and its interval contains it. "
                   "AIPW stays right if the outcome model <i>or</i> the score model is correct."), large=True)

# ============================================================================= placebo
with onglets[4]:
    st.markdown(t("## Un « effet » sur le revenu de 1975 ?", "## An “effect” on 1975 earnings?"))
    st.markdown(t("Le revenu de 1975 est mesuré **avant** le programme : son effet doit être nul. Une méthode qui en trouve "
                  "un n'a pas corrigé tout le biais.",
                  "1975 earnings are measured **before** the programme: the effect must be zero. A method that finds one "
                  "has not removed all the bias."))
    manque = D.manquantes(FONCTIONS_A)
    if manque:
        T.en_attente(t("Section en cours de réalisation (membre 3)", "Section in progress (member 3)"),
                     t("Elle comparera l'effet placebo estimé par IPW et AIPW avec le même calcul dans l'essai.",
                       "It will compare the placebo effect estimated by IPW and AIPW with the same calculation in the experiment."),
                     manque)
    else:
        cov_p = ("age", "educ", "black", "hisp", "marr", "nodegree", "re74", "u74")
        res_p = noms_estimateurs(estimations(obs, "re75", cov_p, 50))
        e_p = D.ecart_welch(nsw.loc[nsw.treat == 1, "re75"], nsw.loc[nsw.treat == 0, "re75"])
        lignes = pd.concat([res_p, pd.DataFrame([{"Estimateur": t("Essai randomisé", "Randomised experiment"),
                                                   "Effet": e_p["effet"], "Bas": e_p["bas"], "Haut": e_p["haut"]}])])
        T.graphique(forest(lignes, 0, t("« Effet » placebo sur le revenu 1975 ($)", "Placebo “effect” on 1975 earnings ($)"),
                           [T.VIOLET] * len(res_p) + [T.VERT], t("effet attendu : 0", "expected effect: 0")))

T.pied()
