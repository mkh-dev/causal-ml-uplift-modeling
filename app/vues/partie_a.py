import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import donnees_app as D
import theme as T

cp = D.cp
T.entete("Partie A · Former",
         "Le piège du biais de sélection",
         "Le programme NSW (1976-77) proposait un emploi encadré à des personnes très éloignées du travail. "
         "Son effet sur les revenus est connu grâce à un tirage au sort. Que se passe-t-il si l'on fait comme si "
         "on ne l'avait pas ?")

nsw, obs = D.lalonde()
ref = D.ecart_welch(nsw.loc[nsw.treat == 1, "re78"], nsw.loc[nsw.treat == 0, "re78"])
naif = D.ecart_welch(obs.loc[obs.treat == 1, "re78"], obs.loc[obs.treat == 0, "re78"])
biais = naif["effet"] - ref["effet"]

c1, c2, c3 = st.columns(3)
with c1:
    T.kpi("Référence expérimentale (ATT)", T.fmt_dollars(ref["effet"], True),
          f"IC 95 % [{T.fmt_dollars(ref['bas'])} ; {T.fmt_dollars(ref['haut'])}]", "good")
with c2:
    T.kpi("Comparaison naïve NSW vs CPS", T.fmt_dollars(naif["effet"], True),
          f"IC 95 % [{T.fmt_dollars(naif['bas'])} ; {T.fmt_dollars(naif['haut'])}]", "bad")
with c3:
    T.kpi("Biais de sélection", T.fmt_dollars(biais, True), "naïf − référence")

st.markdown("<br>", unsafe_allow_html=True)
onglets = st.tabs(["① Deux populations", "② Naïf = effet + biais", "③ Le graphe causal", "④ Corriger le biais",
                   "⑤ Test placebo"])

# ============================================================================= ① populations
with onglets[0]:
    st.markdown("### Les bénéficiaires ne ressemblent pas à la population générale")
    st.caption("Traités NSW (185 personnes), témoins tirés au sort NSW (260) et témoins de l'enquête CPS (15 992).")
    groupes = {"Traités NSW": nsw[nsw.treat == 1], "Témoins NSW (tirés au sort)": nsw[nsw.treat == 0],
               "Témoins CPS (population)": obs[obs.treat == 0]}
    couleurs = {"Traités NSW": T.BLEU, "Témoins NSW (tirés au sort)": "#93C5FD", "Témoins CPS (population)": T.ORANGE}

    g, d = st.columns([1.35, 1], gap="large")
    with g:
        var = st.segmented_control("Variable", ["re75", "re74", "re78", "age", "educ"], default="re75",
                                   format_func={"re75": "Revenu 1975", "re74": "Revenu 1974", "re78": "Revenu 1978",
                                                "age": "Âge", "educ": "Années d'études"}.get)
        var = var or "re75"
        fig = go.Figure()
        for nom in ["Témoins CPS (population)", "Traités NSW"]:
            fig.add_trace(go.Histogram(x=groupes[nom][var], name=nom, histnorm="percent", opacity=0.72,
                                       marker_color=couleurs[nom], nbinsx=40))
        fig.update_layout(barmode="overlay", height=380, title="Distribution comparée",
                          xaxis_title="$ de 1982" if var.startswith("re") else var, yaxis_title="% du groupe")
        st.plotly_chart(fig, width="stretch")
    with d:
        parts = {"Sans revenu en 1975": "u75", "Sans diplôme": "nodegree", "Marié(e)": "marr", "Afro-américain(e)": "black"}
        fig2 = go.Figure()
        for nom in groupes:
            fig2.add_trace(go.Bar(y=list(parts), x=[groupes[nom][c].mean() * 100 for c in parts.values()],
                                  name=nom, orientation="h", marker_color=couleurs[nom],
                                  hovertemplate="%{x:.0f} %<extra>" + nom + "</extra>"))
        fig2.update_layout(barmode="group", height=420, title="Profils (% du groupe)", xaxis_title="%",
                           yaxis=dict(autorange="reversed"), legend=dict(y=-0.25, yanchor="top", orientation="h"))
        st.plotly_chart(fig2, width="stretch")

    tab = pd.DataFrame({nom: g_[["age", "educ", "black", "hisp", "marr", "nodegree", "re74", "re75", "re78"]].mean()
                        for nom, g_ in groupes.items()})
    tab.index = ["Âge", "Années d'études", "Afro-américain(e)", "Hispanique", "Marié(e)", "Sans diplôme",
                 "Revenu 1974 ($)", "Revenu 1975 ($)", "Revenu 1978 ($)"]
    st.dataframe(tab.map(lambda v: f"{v:,.2f}".replace(",", " ").replace(".", ",")), width="stretch")
    T.encadre("<b>À retenir.</b> Les témoins tirés au sort ressemblent aux traités : c'est l'intérêt du tirage au sort. "
              "Les témoins CPS, eux, gagnaient beaucoup plus <i>avant</i> le programme. Les comparer aux traités, "
              "c'est comparer des personnes qui ne se ressemblent pas.")

# ============================================================================= ② décomposition
with onglets[1]:
    st.markdown("### Naïf = effet causal + biais de sélection")
    g, d = st.columns([1.3, 1], gap="large")
    with g:
        fig = go.Figure(go.Waterfall(
            x=["Effet réel (essai)", "Biais de sélection", "Comparaison naïve"],
            measure=["absolute", "relative", "total"], y=[ref["effet"], biais, 0],
            text=[T.fmt_dollars(ref["effet"], True), T.fmt_dollars(biais, True), T.fmt_dollars(naif["effet"], True)],
            textposition="outside", connector=dict(line=dict(color="#CBD5E1")),
            increasing=dict(marker=dict(color=T.VERT)), decreasing=dict(marker=dict(color=T.ROUGE)),
            totals=dict(marker=dict(color="#475569"))))
        fig.update_layout(height=420, title="Décomposition de la comparaison naïve (revenu 1978, $)",
                          yaxis_title="$ de 1982", showlegend=False)
        st.plotly_chart(fig, width="stretch")
    with d:
        st.latex(r"\underbrace{E[Y\mid T=1]-E[Y\mid T=0]}_{\text{naïf}}"
                 r"=\underbrace{E[Y(1)-Y(0)\mid T=1]}_{\text{ATT}}"
                 r"+\underbrace{E[Y(0)\mid T=1]-E[Y(0)\mid T=0]}_{\text{biais de sélection}}")
        T.encadre(f"Le biais vaut <b>{T.fmt_dollars(biais, True)}</b>. Sans programme, les bénéficiaires auraient "
                  "gagné bien moins que la population générale : la comparaison naïve attribue cet écart de départ "
                  "au programme, alors qu'il existait déjà.", "warn")
        T.encadre("L'essai randomisé fait disparaître ce biais : le tirage au sort rend traités et témoins "
                  "comparables en moyenne, y compris sur ce qu'on n'observe pas (motivation, capacités).", "ok")

# ============================================================================= ③ DAG
with onglets[2]:
    st.markdown("### Sur quoi faut-il ajuster ?")
    g, d = st.columns([1.2, 1], gap="large")
    with g:
        pos = {"D": (0, 1.6), "R74": (1.1, 0.9), "R75": (2.2, 0.9), "T": (3.0, 2.0), "Y": (4.4, 1.2), "M": (3.9, 2.7)}
        noms = {"D": "Démo-<br>graphie", "R74": "Revenu<br>1974", "R75": "Revenu<br>1975", "T": "Pro-<br>gramme",
                "Y": "Revenu<br>1978", "M": "Moti-<br>vation"}
        aretes = [("D", "R74"), ("D", "R75"), ("R74", "R75"), ("D", "T"), ("R75", "T"), ("R74", "T"),
                  ("D", "Y"), ("R75", "Y"), ("R74", "Y"), ("T", "Y"), ("M", "T"), ("M", "Y"), ("M", "R75")]
        fig = go.Figure()
        for a, b in aretes:
            coul = T.VERT if (a, b) == ("T", "Y") else (T.VIOLET if a == "M" else "#94A3B8")
            fig.add_annotation(x=pos[b][0], y=pos[b][1], ax=pos[a][0], ay=pos[a][1], xref="x", yref="y",
                               axref="x", ayref="y", showarrow=True, arrowhead=3, arrowsize=1.3, arrowwidth=2,
                               arrowcolor=coul, standoff=40, startstandoff=40)
        for n, (x, y) in pos.items():
            coul = {"T": T.BLEU, "Y": T.VERT, "M": T.VIOLET}.get(n, "#475569")
            fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text", text=[f"<b>{noms[n]}</b>"],
                                     textposition="middle center", textfont=dict(color="#FFFFFF", size=12),
                                     marker=dict(size=78, color=coul, line=dict(color="#FFFFFF", width=3)),
                                     hoverinfo="skip", showlegend=False))
        fig.add_annotation(x=3.9, y=3.25, text="non observée", showarrow=False, font=dict(color=T.VIOLET, size=12))
        fig.update_layout(height=470, xaxis=dict(visible=False, range=[-0.7, 5.1]),
                          yaxis=dict(visible=False, range=[0.35, 3.45]), title="Graphe causal proposé (à critiquer)",
                          margin=dict(t=60))
        st.plotly_chart(fig, width="stretch")
    with d:
        st.markdown("**Chemins « par la porte de derrière » de T vers Y** (ils créent une corrélation sans causalité) :")
        st.markdown("- T ← Démographie → Y\n- T ← Revenu 74 → Y, T ← Revenu 75 → Y\n- T ← Motivation → Y "
                    "(motivation **non observée**)")
        T.encadre("<b>Stratégie.</b> Ajuster sur la démographie et les revenus passés bloque les chemins observés. "
                  "Il faut en plus supposer que la motivation n'agit sur le programme et sur le revenu qu'<i>à travers</i> "
                  "ces variables : c'est l'hypothèse d'<b>ignorabilité</b>, qu'aucune donnée ne peut prouver.")
        T.encadre("<b>À ne pas faire.</b> Ajuster sur une variable mesurée <i>après</i> le début du programme "
                  "(revenu 78, emploi trouvé en 1977) : c'est un médiateur ou un collisionneur, pas un facteur de confusion.",
                  "warn")

# ============================================================================= ④ correction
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


with onglets[3]:
    st.markdown("### Score de propension, support commun et estimateurs de l'ATT")
    manque = D.manquantes(FONCTIONS_A)
    if manque:
        T.en_attente("Cette section s'active automatiquement dès que les membres 2 et 3 ont codé leurs fonctions",
                     "Elle affichera la distribution du score de propension (recouvrement), puis un forest plot des quatre "
                     "estimateurs de l'ATT avec leurs intervalles bootstrap, comparés à la référence expérimentale.",
                     manque)
        st.markdown("<br>", unsafe_allow_html=True)
        T.etapes([("Score de propension.", "Probabilité d'être traité sachant ses caractéristiques, par régression logistique."),
                  ("Support commun.", "On ne garde que les témoins dont le score ressemble à celui d'un traité."),
                  ("Quatre estimateurs.", "g-computation, IPW, appariement et AIPW (doublement robuste)."),
                  ("Bootstrap.", "Intervalles de confiance en ré-estimant le score à chaque réplique.")])
    else:
        n_boot = st.select_slider("Répliques bootstrap", [20, 50, 100, 200], value=50,
                                  help="Plus de répliques = intervalles plus précis, mais calcul plus long.")
        X = cp.matrice_ps(obs)
        ps = cp.score_propension(X, obs.treat.values)
        g, d = st.columns([1, 1.25], gap="large")
        with g:
            lg = np.log(ps / (1 - ps))
            fig = go.Figure()
            fig.add_trace(go.Histogram(x=lg[obs.treat == 0], name="Témoins CPS", histnorm="percent",
                                       marker_color=T.ORANGE, opacity=.7, nbinsx=50))
            fig.add_trace(go.Histogram(x=lg[obs.treat == 1], name="Traités NSW", histnorm="percent",
                                       marker_color=T.BLEU, opacity=.7, nbinsx=30))
            fig.update_layout(barmode="overlay", height=400, title="Recouvrement du score (échelle logit)",
                              xaxis_title="logit du score de propension", yaxis_title="% du groupe")
            st.plotly_chart(fig, width="stretch")
            obs_s, ps_s = cp.restreindre_support(obs, ps)
            w = cp.poids_att(obs_s.treat.values, ps_s)
            st.caption(f"Support commun : {int((obs_s.treat == 0).sum()):,} témoins gardés sur "
                       f"{int((obs.treat == 0).sum()):,} · taille effective pondérée : "
                       f"{cp.taille_effective(w[obs_s.treat.values == 0]):,.0f}".replace(",", " "))
        with d:
            res = estimations(obs, "re78", tuple(cp.COVARIABLES), n_boot)
            lignes = pd.concat([pd.DataFrame([{"Estimateur": "Naïf", "Effet": naif["effet"], "Bas": naif["bas"],
                                               "Haut": naif["haut"]}]), res,
                                pd.DataFrame([{"Estimateur": "Essai randomisé", "Effet": ref["effet"],
                                               "Bas": ref["bas"], "Haut": ref["haut"]}])])
            coul = [T.ROUGE] + [T.INDIGO] * len(res) + [T.VERT]
            fig = go.Figure(go.Scatter(
                x=lignes.Effet, y=lignes.Estimateur, mode="markers",
                marker=dict(size=13, color=coul, line=dict(color="#FFFFFF", width=2)),
                error_x=dict(type="data", symmetric=False, array=lignes.Haut - lignes.Effet,
                             arrayminus=lignes.Effet - lignes.Bas, color="#94A3B8", thickness=2),
                hovertemplate="%{y} : %{x:,.0f} $<extra></extra>"))
            fig.add_vline(x=ref["effet"], line=dict(color=T.VERT, dash="dash"), annotation_text="essai",
                          annotation_position="top")
            fig.add_vline(x=0, line=dict(color="#CBD5E1"))
            fig.update_layout(height=420, title="Effet du programme sur le revenu 1978 (ATT, $)",
                              yaxis=dict(autorange="reversed"), xaxis_title="$ de 1982")
            st.plotly_chart(fig, width="stretch")
        T.encadre("<b>Lecture.</b> Un estimateur est convaincant si son point tombe près de la ligne verte (l'essai) "
                  "et si son intervalle la contient. L'AIPW combine un modèle du résultat et le score de propension : "
                  "il reste juste si l'un des deux est bien spécifié (double robustesse).", "ok")

# ============================================================================= ⑤ placebo
with onglets[4]:
    st.markdown("### Test placebo : un « effet » sur le revenu de 1975")
    st.markdown("Le revenu de 1975 est mesuré **avant** le programme : son effet doit être nul. Si une méthode trouve "
                "un effet, c'est qu'elle n'a pas corrigé tout le biais.")
    manque = D.manquantes(FONCTIONS_A)
    if manque:
        T.en_attente("S'active avec les fonctions du membre 3",
                     "Comparera l'« effet » placebo estimé par IPW et AIPW (ajustement sur ce qui précède 1975) "
                     "avec le même calcul dans l'essai.", manque)
    else:
        cov_p = ("age", "educ", "black", "hisp", "marr", "nodegree", "re74", "u74")
        res_p = estimations(obs, "re75", cov_p, 50)
        essai_p = D.ecart_welch(nsw.loc[nsw.treat == 1, "re75"], nsw.loc[nsw.treat == 0, "re75"])
        lignes = pd.concat([res_p, pd.DataFrame([{"Estimateur": "Essai randomisé", "Effet": essai_p["effet"],
                                                   "Bas": essai_p["bas"], "Haut": essai_p["haut"]}])])
        fig = go.Figure(go.Scatter(x=lignes.Effet, y=lignes.Estimateur, mode="markers",
                                   marker=dict(size=13, color=T.VIOLET),
                                   error_x=dict(type="data", symmetric=False, array=lignes.Haut - lignes.Effet,
                                                arrayminus=lignes.Effet - lignes.Bas, color="#94A3B8")))
        fig.add_vline(x=0, line=dict(color=T.VERT, dash="dash"), annotation_text="effet attendu : 0")
        fig.update_layout(height=360, yaxis=dict(autorange="reversed"), xaxis_title="$ de 1982",
                          title="« Effet » placebo sur le revenu 1975")
        st.plotly_chart(fig, width="stretch")

T.pied()
