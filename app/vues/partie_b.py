import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

import dessins as S
import donnees_app as D
import theme as T

hill = D.hillstrom()
BRAS = {"Mens E-Mail": "E-mail Hommes", "Womens E-Mail": "E-mail Femmes", "No E-Mail": "Aucun e-mail"}
COUL_BRAS = {"E-mail Hommes": T.ENCRE, "E-mail Femmes": "#C2185B", "Aucun e-mail": T.CRAYON}
hill = hill.assign(bras=hill.segment.map(BRAS))
effectifs = hill.bras.value_counts().reindex(list(BRAS.values()))
p_srm = stats.chisquare(effectifs.values).pvalue
temoin = hill[hill.bras == "Aucun e-mail"]

T.titre_page("Partie B. Cibler",
             "L'A/B test e-mail de Hillstrom",
             "En 2008, une enseigne de vente à distance tire au sort 64 000 clients récents en trois groupes. Pendant deux "
             "semaines, on note qui visite le site, qui achète et combien.")
S.illus_courrier()

T.chiffres([(f"{temoin.visit.mean():.1%}".replace(".", ","), "des clients visitent le site sans e-mail", "le taux de base"),
            (f"p = {p_srm:.2f}".replace(".", ","), "au test de répartition (SRM)",
             "le tirage au sort est sain" if p_srm > .01 else "problème de répartition !"),
            (f"{len(hill):,}".replace(",", " "), "clients, environ un tiers par enveloppe", "")])

onglets = st.tabs(["Effet moyen par e-mail", "Qui réagit ?", "Uplift prédit par les modèles"])

# ============================================================================= effets moyens
with onglets[0]:
    st.markdown("## Ce que change l'e-mail, en moyenne")
    INDIC = {"visit": ("Visite", "points de %", 100), "conversion": ("Achat", "points de %", 100),
             "spend": ("Dépense", "$ par client", 1)}
    cols = st.columns(3, gap="medium")
    for col_st, (col, (lab, unite, k)) in zip(cols, INDIC.items()):
        fig = go.Figure()
        for bras in ["E-mail Hommes", "E-mail Femmes"]:
            e = D.ecart_welch(hill.loc[hill.bras == bras, col], temoin[col])
            fig.add_trace(go.Bar(x=[bras.replace("E-mail ", "")], y=[e["effet"] * k], marker_color=COUL_BRAS[bras],
                                 marker_line=dict(color=T.TEXTE, width=1.2), showlegend=False,
                                 error_y=dict(type="data", symmetric=False, array=[(e["haut"] - e["effet"]) * k],
                                              arrayminus=[(e["effet"] - e["bas"]) * k], color=T.TEXTE, thickness=1.6),
                                 text=[f"{e['effet'] * k:+.2f}".replace(".", ",")], textposition="inside",
                                 insidetextanchor="start", textfont=dict(color="#FFFFFF", size=14,
                                                                         family="Bricolage Grotesque"),
                                 hovertemplate=f"%{{y:+.2f}} {unite}<extra>{bras}</extra>"))
        fig.add_hline(y=0, line=dict(color=T.TEXTE, width=1))
        fig.update_layout(height=340, title=lab, yaxis_title=unite, bargap=.45)
        with col_st:
            st.plotly_chart(fig, width="stretch")
    T.postit("Lecture", "Les deux e-mails font nettement venir des clients sur le site, l'e-mail Hommes encore plus que "
             "l'e-mail Femmes. Sur l'achat et la dépense, les effets sont plus petits et bien plus incertains : peu de "
             "clients achètent en deux semaines, les intervalles sont donc larges.", large=True)

# ============================================================================= hétérogénéité
with onglets[1]:
    st.markdown("## L'effet dépend du client")
    st.markdown("Uplift **observé** directement sur les données tirées au sort : taux de visite des clients qui ont reçu "
                "l'e-mail, moins celui des clients du même groupe qui ne l'ont pas reçu.")
    a, b = st.columns([1, 1.2])
    with a:
        bras_sel = st.radio("E-mail", ["E-mail Femmes", "E-mail Hommes"], horizontal=True)
    with b:
        DIMS = {"Achète des articles femmes": "womens", "Achète des articles hommes": "mens", "Nouveau client": "newbie",
                "Canal d'achat": "channel", "Zone": "zip_code", "Dépense passée": "history_segment",
                "Récence du dernier achat": "recence_grp"}
        dim_lab = st.selectbox("Découper par", list(DIMS))
    dim = DIMS[dim_lab]
    h = hill.assign(recence_grp=pd.cut(hill.recency, [0, 3, 6, 9, 12],
                                       labels=["1 à 3 mois", "4 à 6 mois", "7 à 9 mois", "10 à 12 mois"]))
    h = h[h.bras.isin([bras_sel, "Aucun e-mail"])]
    lignes = []
    for niv, g_ in h.groupby(dim, observed=True):
        e = D.ecart_welch(g_.loc[g_.bras == bras_sel, "visit"], g_.loc[g_.bras == "Aucun e-mail", "visit"])
        lab = {0: "Non", 1: "Oui"}.get(niv, str(niv)) if dim in ("womens", "mens", "newbie") else str(niv)
        lignes.append({"Groupe": lab, "Uplift": e["effet"] * 100, "Bas": e["bas"] * 100, "Haut": e["haut"] * 100,
                       "n": len(g_)})
    het = pd.DataFrame(lignes)
    moy = D.ecart_welch(h.loc[h.bras == bras_sel, "visit"], h.loc[h.bras == "Aucun e-mail", "visit"])["effet"] * 100
    fig = go.Figure(go.Bar(x=het.Groupe, y=het.Uplift, marker_color=COUL_BRAS[bras_sel],
                           marker_line=dict(color=T.TEXTE, width=1.2),
                           error_y=dict(type="data", symmetric=False, array=het.Haut - het.Uplift,
                                        arrayminus=het.Uplift - het.Bas, color=T.TEXTE),
                           customdata=het.n, text=[f"{u:+.1f}".replace(".", ",") for u in het.Uplift],
                           textposition="inside", insidetextanchor="start",
                           textfont=dict(color="#FFFFFF", size=14, family="Bricolage Grotesque"),
                           hovertemplate="%{x} : %{y:+.2f} pts<br>%{customdata:,} clients<extra></extra>"))
    fig.add_hline(y=moy, line=dict(color=T.ROUGE, dash="dot", width=2))
    fig.add_annotation(x=1, xref="paper", y=moy, text=f"moyenne {moy:+.1f} pts".replace(".", ","), showarrow=False,
                       xanchor="right", yanchor="bottom", font=dict(family="Caveat", size=21, color=T.ROUGE))
    fig.update_layout(height=430, title=f"Uplift sur la visite selon « {dim_lab.lower()} »", yaxis_title="points de %",
                      bargap=.35)
    st.plotly_chart(fig, width="stretch")
    T.postit("C'est tout l'intérêt du ciblage",
             "Si l'effet était le même pour tous, l'effet moyen suffirait. Ici, l'e-mail Femmes agit surtout sur les "
             "clients qui achètent déjà des articles femmes : l'envoyer aux autres coûte presque autant pour un gain bien "
             "plus faible.", bleu=True, large=True)

# ============================================================================= uplift prédit
with onglets[2]:
    st.markdown("## Quatre modèles pour prédire l'uplift")
    up = D.uplifts_test()
    if up is None:
        T.en_attente("Section en cours de réalisation (membre 4)",
                     "Elle affichera l'uplift prédit par chaque méta-apprenant et leur accord.",
                     ["s_learner", "t_learner", "x_learner", "dr_learner"])
    else:
        st.caption("Uplifts prédits sur l'échantillon test (30 % des clients des bras e-mail Femmes et aucun e-mail), "
                   "lus dans donnees/uplifts_test.csv produit par le notebook B1.")
        g, d = st.columns([1.3, 1], gap="large")
        with g:
            fig = go.Figure()
            for k in D.APPRENANTS:
                fig.add_trace(go.Violin(y=up[k] * 100, name=k, line_color=T.COULEURS_APPRENANTS[k],
                                        fillcolor=T.COULEURS_APPRENANTS[k], opacity=.45, box_visible=True,
                                        meanline_visible=True, points=False))
            fig.update_layout(height=430, showlegend=False, yaxis_title="uplift prédit (points de %)",
                              title=f"Uplift prédit sur {len(up):,} clients test".replace(",", " "))
            st.plotly_chart(fig, width="stretch")
        with d:
            corr = up[D.APPRENANTS].corr()
            fig = go.Figure(go.Heatmap(z=corr.values, x=D.APPRENANTS, y=D.APPRENANTS, zmin=0, zmax=1,
                                       colorscale=[[0, "#FFFFFF"], [1, T.ENCRE]],
                                       text=np.round(corr.values, 2), texttemplate="%{text}", showscale=False))
            fig.update_layout(height=430, title="Les modèles sont-ils d'accord ?", yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig, width="stretch")
        par = up.groupby("womens")[D.APPRENANTS].mean().mul(100).T
        par.columns = ["N'achète pas d'articles femmes", "Achète des articles femmes"]
        st.dataframe(par.map(lambda v: f"{v:+.2f} pts".replace(".", ",")), width="stretch")
        T.note("Les quatre modèles retrouvent le même message : les acheteuses d'articles femmes réagissent bien plus.")
        st.page_link("vues/ciblage.py", label="Passer à la décision : qui doit recevoir l'e-mail ?", icon=":material/target:")

T.pied()
