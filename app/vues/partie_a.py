import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import dessins as S
import donnees_app as D
import theme as T

cp = D.cp
nsw, obs = D.lalonde()
ref = D.ecart_welch(nsw.loc[nsw.treat == 1, "re78"], nsw.loc[nsw.treat == 0, "re78"])
naif = D.ecart_welch(obs.loc[obs.treat == 1, "re78"], obs.loc[obs.treat == 0, "re78"])
biais = naif["effet"] - ref["effet"]

T.titre_page("Partie A. Former",
             "Le piège du biais de sélection",
             "Le National Supported Work (1976-77) offrait un emploi encadré à des personnes très éloignées du travail. "
             "On connaît son effet grâce au tirage au sort. Que se passe-t-il si l'on fait comme si on ne l'avait pas ?")

T.chiffres([(T.fmt_dollars(ref["effet"], True), "effet réel sur le revenu 1978 (essai randomisé)",
             f"IC 95 % : {T.fmt_dollars(ref['bas'])} à {T.fmt_dollars(ref['haut'])}"),
            (T.fmt_dollars(naif["effet"], True), "comparaison naïve avec la population générale (CPS)", ""),
            (T.fmt_dollars(biais, True), "biais de sélection : l'écart entre les deux", "c'est lui qu'il faut corriger")],
           [T.STABILO_VERT, T.STABILO_ROSE, T.STABILO])

onglets = st.tabs(["Deux populations", "Naïf = effet + biais", "Le graphe causal", "Corriger le biais", "Test placebo"])

# ============================================================================= deux populations
with onglets[0]:
    st.markdown("## Les bénéficiaires ne ressemblent pas à la population")
    groupes = {"Traités NSW": nsw[nsw.treat == 1], "Témoins NSW (tirés au sort)": nsw[nsw.treat == 0],
               "Population CPS": obs[obs.treat == 0]}
    couleurs = {"Traités NSW": T.ENCRE, "Témoins NSW (tirés au sort)": T.ENCRE_PALE, "Population CPS": T.ROUGE}
    g, d = st.columns([1.3, 1], gap="large")
    with g:
        var = st.segmented_control("Variable comparée", ["re75", "re74", "re78", "age", "educ"], default="re75",
                                   format_func={"re75": "Revenu 1975", "re74": "Revenu 1974", "re78": "Revenu 1978",
                                                "age": "Âge", "educ": "Années d'études"}.get) or "re75"
        fig = go.Figure()
        for nom in ["Population CPS", "Traités NSW"]:
            fig.add_trace(go.Histogram(x=groupes[nom][var], name=nom, histnorm="percent", opacity=.62,
                                       marker_color=couleurs[nom], nbinsx=40))
        fig.update_layout(barmode="overlay", height=400, title="Distribution comparée",
                          xaxis_title="$ de 1982" if var.startswith("re") else None, yaxis_title="% du groupe")
        if var == "re75":
            part0 = groupes["Traités NSW"]["u75"].mean() * 100
            T.note_graphique(fig, 300, part0 * .9, f"{part0:.0f} % des bénéficiaires<br>ne gagnaient rien", ax=90, ay=10)
        st.plotly_chart(fig, width="stretch")
    with d:
        parts = {"Sans revenu en 1975": "u75", "Sans diplôme": "nodegree", "Marié(e)": "marr"}
        fig2 = go.Figure()
        for nom in groupes:
            fig2.add_trace(go.Bar(x=list(parts), y=[groupes[nom][c].mean() * 100 for c in parts.values()], name=nom,
                                  marker_color=couleurs[nom], hovertemplate="%{y:.0f} %<extra>" + nom + "</extra>"))
        fig2.update_layout(barmode="group", height=400, title="Profils, en % du groupe", yaxis_title="%",
                           legend=dict(y=-0.18, yanchor="top"))
        st.plotly_chart(fig2, width="stretch")
    T.postit("À retenir",
             "Les témoins tirés au sort ressemblent aux traités : c'est tout l'intérêt du tirage au sort. La population "
             "générale, elle, gagnait beaucoup plus <i>avant</i> le programme. Comparer les deux, c'est comparer des "
             "personnes qui ne se ressemblent pas.", large=True)

# ============================================================================= décomposition
with onglets[1]:
    st.markdown("## Naïf = effet + biais")
    g, d = st.columns([1.3, 1], gap="large")
    with g:
        fig = go.Figure(go.Waterfall(
            x=["Effet réel (essai)", "Biais de sélection", "Comparaison naïve"],
            measure=["absolute", "relative", "total"], y=[ref["effet"], biais, 0],
            text=[T.fmt_dollars(ref["effet"], True), T.fmt_dollars(biais, True), T.fmt_dollars(naif["effet"], True)],
            textposition="outside", textfont=dict(family="Bricolage Grotesque", size=16),
            connector=dict(line=dict(color=T.CRAYON, dash="dot")),
            increasing=dict(marker=dict(color=T.STABILO_VERT, line=dict(color=T.ENCRE, width=2))),
            decreasing=dict(marker=dict(color=T.STABILO_ROSE, line=dict(color=T.ROUGE, width=2))),
            totals=dict(marker=dict(color="#FFFFFF", line=dict(color=T.ROUGE, width=2.5)))))
        fig.update_layout(height=440, title="Décomposition du revenu 1978 ($)", showlegend=False,
                          yaxis=dict(range=[min(naif["effet"], biais) * 1.3, ref["effet"] * 3]))
        T.note_graphique(fig, "Biais de sélection", biais * .55, "l'écart existait<br>avant le programme",
                         ax=110, ay=-20, rouge=True)
        st.plotly_chart(fig, width="stretch")
    with d:
        st.latex(r"\underbrace{E[Y\mid T=1]-E[Y\mid T=0]}_{\text{naïf}}=\underbrace{E[Y(1)-Y(0)\mid T=1]}_{\text{ATT}}"
                 r"+\underbrace{E[Y(0)\mid T=1]-E[Y(0)\mid T=0]}_{\text{biais}}")
        T.note(f"Le biais vaut {T.fmt_dollars(biais, True)} : sans programme, les bénéficiaires auraient gagné bien "
               "moins que la population générale.", rouge=True)
        T.postit("Pourquoi l'essai y échappe",
                 "Le tirage au sort rend traités et témoins comparables en moyenne, même sur ce qu'on n'observe pas : "
                 "motivation, santé, réseau. Le biais disparaît, la différence de moyennes donne l'effet.", bleu=True)

# ============================================================================= DAG
with onglets[2]:
    st.markdown("## Sur quoi faut-il ajuster ?")
    S.illus_dag()
    g, d = st.columns(2, gap="large")
    with g:
        st.markdown("**Les chemins par la porte de derrière** relient le programme au revenu sans passer par l'effet "
                    "du programme. Ils fabriquent de la corrélation sans causalité :")
        st.markdown("- programme ← démographie → revenu 78\n- programme ← revenus 74-75 → revenu 78\n"
                    "- programme ← motivation → revenu 78 (motivation **non observée**)")
    with d:
        T.postit("La stratégie",
                 "Ajuster sur la démographie et les revenus passés bloque les chemins observés. Il faut en plus supposer "
                 "que la motivation n'agit qu'<i>à travers</i> ces variables : c'est l'hypothèse d'ignorabilité, "
                 "qu'aucune donnée ne peut prouver.")
        T.note("Ne jamais ajuster sur une variable mesurée après le début du programme (revenu 78, emploi trouvé en "
               "1977) : c'est un médiateur, pas un facteur de confusion.", rouge=True)

# ============================================================================= correction
FONCTIONS_A = ["score_propension", "restreindre_support", "att_regression", "att_ipw", "att_appariement", "att_aipw"]


@st.cache_data(show_spinner="Estimation de l'ATT et des intervalles bootstrap…")
def estimations(df: pd.DataFrame, y: str, cov: tuple, n_boot: int) -> pd.DataFrame:
    lignes = []
    for est, nom in [("regression", "g-computation"), ("ipw", "IPW"), ("appariement", "Appariement"), ("aipw", "AIPW")]:
        eff = cp.pipeline_att(df, est, y=y, covariables=list(cov))
        try:
            bas, haut = cp.bootstrap(df, est, n_boot=n_boot, seed=0, y=y, covariables=list(cov))
        except NotImplementedError:
            bas, haut = np.nan, np.nan
        lignes.append({"Estimateur": nom, "Effet": eff, "Bas": bas, "Haut": haut})
    return pd.DataFrame(lignes)


def forest(lignes: pd.DataFrame, cible: float, titre: str, couleurs: list[str], note: str) -> go.Figure:
    fig = go.Figure(go.Scatter(
        x=lignes.Effet, y=lignes.Estimateur, mode="markers",
        marker=dict(size=15, color=couleurs, line=dict(color="#FFFFFF", width=2), symbol="diamond"),
        error_x=dict(type="data", symmetric=False, array=lignes.Haut - lignes.Effet,
                     arrayminus=lignes.Effet - lignes.Bas, color=T.GRAPHITE, thickness=2, width=6),
        hovertemplate="%{y} : %{x:,.0f} $<extra></extra>"))
    fig.add_vline(x=cible, line=dict(color="#1E8A5A", width=2.5, dash="dash"))
    fig.add_annotation(x=cible, y=1.02, yref="paper", text=note, showarrow=False, yanchor="bottom",
                       font=dict(family="Caveat", size=21, color="#1E8A5A"))
    fig.update_layout(height=430, title=titre, yaxis=dict(autorange="reversed"), xaxis_title="$ de 1982", margin=dict(t=100))
    return fig


with onglets[3]:
    st.markdown("## Retrouver l'effet sans le tirage au sort")
    manque = D.manquantes(FONCTIONS_A)
    if manque:
        T.en_attente("Cette page se remplira toute seule",
                     "Dès que les membres 2 et 3 auront codé leurs fonctions, on verra ici le recouvrement du score de "
                     "propension, puis les quatre estimateurs de l'ATT avec leurs intervalles, face à l'essai.", manque)
        T.etapes([("Score de propension.", "Probabilité d'être traité, sachant ses caractéristiques."),
                  ("Support commun.", "Ne garder que les témoins qui ressemblent à un traité."),
                  ("Quatre estimateurs.", "g-computation, IPW, appariement et AIPW."),
                  ("Bootstrap.", "Des intervalles qui tiennent compte de l'estimation du score.")])
    else:
        n_boot = st.select_slider("Répliques bootstrap", [20, 50, 100, 200], value=50)
        X = cp.matrice_ps(obs)
        ps = cp.score_propension(X, obs.treat.values)
        g, d = st.columns([1, 1.25], gap="large")
        with g:
            lg = np.log(ps / (1 - ps))
            fig = go.Figure()
            fig.add_trace(go.Histogram(x=lg[obs.treat == 0], name="Population CPS", histnorm="percent",
                                       marker_color=T.ROUGE, opacity=.55, nbinsx=50))
            fig.add_trace(go.Histogram(x=lg[obs.treat == 1], name="Traités NSW", histnorm="percent",
                                       marker_color=T.ENCRE, opacity=.65, nbinsx=30))
            fig.update_layout(barmode="overlay", height=430, title="Recouvrement du score (logit)",
                              xaxis_title="logit du score de propension", yaxis_title="% du groupe")
            st.plotly_chart(fig, width="stretch")
            obs_s, ps_s = cp.restreindre_support(obs, ps)
            w = cp.poids_att(obs_s.treat.values, ps_s)
            T.note(f"{int((obs_s.treat == 0).sum()):,} témoins sur {int((obs.treat == 0).sum()):,} ressemblent à un traité, "
                   f"soit une taille effective de {cp.taille_effective(w[obs_s.treat.values == 0]):,.0f}.".replace(",", " "))
        with d:
            res = estimations(obs, "re78", tuple(cp.COVARIABLES), n_boot)
            lignes = pd.concat([pd.DataFrame([{"Estimateur": "Naïf", "Effet": naif["effet"], "Bas": naif["bas"],
                                               "Haut": naif["haut"]}]), res,
                                pd.DataFrame([{"Estimateur": "Essai randomisé", "Effet": ref["effet"], "Bas": ref["bas"],
                                               "Haut": ref["haut"]}])])
            st.plotly_chart(forest(lignes, ref["effet"], "Effet du programme (ATT, $)",
                                   [T.ROUGE] + [T.ENCRE] * len(res) + ["#1E8A5A"], "l'essai"), width="stretch")
        T.postit("Comment lire", "Un estimateur convainc si son losange tombe près de la ligne verte et si son intervalle "
                 "la contient. L'AIPW reste juste si le modèle du revenu <i>ou</i> celui du score est bon.", large=True)

# ============================================================================= placebo
with onglets[4]:
    st.markdown("## Un « effet » sur le revenu de 1975 ?")
    st.markdown("Le revenu de 1975 est mesuré **avant** le programme : son effet doit être nul. Une méthode qui en trouve "
                "un n'a pas corrigé tout le biais.")
    manque = D.manquantes(FONCTIONS_A)
    if manque:
        T.en_attente("En attente des fonctions du membre 3",
                     "On comparera ici l'effet placebo estimé par IPW et AIPW avec le même calcul dans l'essai.", manque)
    else:
        cov_p = ("age", "educ", "black", "hisp", "marr", "nodegree", "re74", "u74")
        res_p = estimations(obs, "re75", cov_p, 50)
        e_p = D.ecart_welch(nsw.loc[nsw.treat == 1, "re75"], nsw.loc[nsw.treat == 0, "re75"])
        lignes = pd.concat([res_p, pd.DataFrame([{"Estimateur": "Essai randomisé", "Effet": e_p["effet"],
                                                   "Bas": e_p["bas"], "Haut": e_p["haut"]}])])
        st.plotly_chart(forest(lignes, 0, "« Effet » placebo sur le revenu 1975 ($)",
                               ["#6C4AB6"] * len(res_p) + ["#1E8A5A"], "effet attendu : 0"), width="stretch")

T.pied()
