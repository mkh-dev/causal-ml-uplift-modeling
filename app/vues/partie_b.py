import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

import dessins as S
import donnees_app as D
import theme as T

t = T.t
hill = D.hillstrom()
BRAS = {"Mens E-Mail": t("E-mail Hommes", "Men's e-mail"), "Womens E-Mail": t("E-mail Femmes", "Women's e-mail"),
        "No E-Mail": t("Aucun e-mail", "No e-mail")}
H, F, AUCUN = BRAS["Mens E-Mail"], BRAS["Womens E-Mail"], BRAS["No E-Mail"]
COUL_BRAS = {H: T.ENCRE, F: T.ROSE, AUCUN: T.CRAYON}
COURT = {H: t("Hommes", "Men"), F: t("Femmes", "Women")}
hill = hill.assign(bras=hill.segment.map(BRAS))
effectifs = hill.bras.value_counts().reindex(list(BRAS.values()))
p_srm = stats.chisquare(effectifs.values).pvalue
temoin = hill[hill.bras == AUCUN]
PTS = t("points de %", "percentage points")

T.titre_page(t("Partie B. Cibler", "Part B. Targeting"),
             t("L'A/B test e-mail de Hillstrom", "Hillstrom's e-mail A/B test"),
             t("En 2008, une enseigne de vente à distance tire au sort 64 000 clients récents en trois groupes. Pendant "
               "deux semaines, on note qui visite le site, qui achète et combien.",
               "In 2008, a mail-order retailer randomly split 64,000 recent customers into three groups. For two weeks, "
               "it recorded who visited the website, who bought, and how much."))
S.illus_courrier()

T.chiffres([(T.pourcent(temoin.visit.mean(), 1), t("des clients visitent le site sans e-mail", "of customers visit without an e-mail"),
             t("le taux de base", "the baseline rate")),
            (f"p = {T.nombre(p_srm, 2)}", t("au test de répartition (SRM)", "on the sample ratio test (SRM)"),
             t("le tirage au sort est sain", "randomisation is sound") if p_srm > .01
             else t("problème de répartition !", "allocation problem!")),
            (T.nombre(len(hill)), t("clients, environ un tiers par enveloppe", "customers, about a third per envelope"), "")])

onglets = st.tabs([t("Effet moyen par e-mail", "Average effect per e-mail"), t("Qui réagit ?", "Who responds?"),
                   t("Uplift prédit par les modèles", "Uplift predicted by the models")])

# ============================================================================= effets moyens
with onglets[0]:
    st.markdown(t("## Ce que change l'e-mail, en moyenne", "## What the e-mail changes, on average"))
    INDIC = {"visit": (t("Visite", "Visit"), PTS, 100), "conversion": (t("Achat", "Purchase"), PTS, 100),
             "spend": (t("Dépense", "Spend"), t("$ par client", "$ per customer"), 1)}
    cols = st.columns(3, gap="medium")
    for col_st, (col, (lab, unite, k)) in zip(cols, INDIC.items()):
        fig = go.Figure()
        for bras in [H, F]:
            e = D.ecart_welch(hill.loc[hill.bras == bras, col], temoin[col])
            fig.add_trace(go.Bar(x=[COURT[bras]], y=[e["effet"] * k], marker_color=COUL_BRAS[bras],
                                 marker_line=dict(color=T.TEXTE, width=1.2), showlegend=False,
                                 error_y=dict(type="data", symmetric=False, array=[(e["haut"] - e["effet"]) * k],
                                              arrayminus=[(e["effet"] - e["bas"]) * k], color=T.TEXTE, thickness=1.6),
                                 text=[T.nombre(e["effet"] * k, 2, True)], textposition="inside",
                                 insidetextanchor="start", textfont=dict(color="#FFFFFF", size=14, family="Bricolage Grotesque"),
                                 hovertemplate=f"%{{y:+.2f}} {unite}<extra>{bras}</extra>"))
        fig.add_hline(y=0, line=dict(color=T.TEXTE, width=1))
        fig.update_layout(height=340, title=lab, yaxis_title=unite, bargap=.45)
        with col_st:
            T.graphique(fig)
    T.postit(t("Lecture", "Reading"),
             t("Les deux e-mails font nettement venir des clients sur le site, l'e-mail Hommes encore plus que l'e-mail "
               "Femmes. Sur l'achat et la dépense, les effets sont plus petits et bien plus incertains : peu de clients "
               "achètent en deux semaines, les intervalles sont donc larges.",
               "Both e-mails clearly bring customers to the website, the men's e-mail even more than the women's. On "
               "purchases and spend, effects are smaller and far more uncertain: few customers buy within two weeks, so "
               "the intervals are wide."), large=True)

# ============================================================================= hétérogénéité
with onglets[1]:
    st.markdown(t("## L'effet dépend du client", "## The effect depends on the customer"))
    st.markdown(t("Uplift **observé** directement sur les données tirées au sort : taux de visite des clients qui ont reçu "
                  "l'e-mail, moins celui des clients du même groupe qui ne l'ont pas reçu.",
                  "Uplift **observed** directly on the randomised data: visit rate of customers who got the e-mail, minus "
                  "that of customers in the same group who did not."))
    a, b = st.columns([1, 1.2])
    with a:
        bras_sel = st.radio(t("E-mail", "E-mail"), [F, H], horizontal=True)
    with b:
        DIMS = {t("Achète des articles femmes", "Buys women's items"): "womens",
                t("Achète des articles hommes", "Buys men's items"): "mens",
                t("Nouveau client", "New customer"): "newbie", t("Canal d'achat", "Purchase channel"): "channel",
                t("Zone", "Area"): "zip_code", t("Dépense passée", "Past spend"): "history_segment",
                t("Récence du dernier achat", "Recency of last purchase"): "recence_grp"}
        dim_lab = st.selectbox(t("Découper par", "Split by"), list(DIMS))
    dim = DIMS[dim_lab]
    mois = t("mois", "months")
    h = hill.assign(recence_grp=pd.cut(hill.recency, [0, 3, 6, 9, 12],
                                       labels=[f"1–3 {mois}", f"4–6 {mois}", f"7–9 {mois}", f"10–12 {mois}"]))
    h = h[h.bras.isin([bras_sel, AUCUN])]
    lignes = []
    for niv, g_ in h.groupby(dim, observed=True):
        e = D.ecart_welch(g_.loc[g_.bras == bras_sel, "visit"], g_.loc[g_.bras == AUCUN, "visit"])
        lab = {0: t("Non", "No"), 1: t("Oui", "Yes")}.get(niv, str(niv)) if dim in ("womens", "mens", "newbie") else str(niv)
        lignes.append({"Groupe": lab, "Uplift": e["effet"] * 100, "Bas": e["bas"] * 100, "Haut": e["haut"] * 100,
                       "n": len(g_)})
    het = pd.DataFrame(lignes)
    moy = D.ecart_welch(h.loc[h.bras == bras_sel, "visit"], h.loc[h.bras == AUCUN, "visit"])["effet"] * 100
    fig = go.Figure(go.Bar(x=het.Groupe, y=het.Uplift, marker_color=COUL_BRAS[bras_sel],
                           marker_line=dict(color=T.TEXTE, width=1.2),
                           error_y=dict(type="data", symmetric=False, array=het.Haut - het.Uplift,
                                        arrayminus=het.Uplift - het.Bas, color=T.TEXTE),
                           customdata=het.n, text=[T.nombre(u, 1, True) for u in het.Uplift],
                           textposition="inside", insidetextanchor="start",
                           textfont=dict(color="#FFFFFF", size=14, family="Bricolage Grotesque"),
                           hovertemplate="%{x} : %{y:+.2f} pts<br>%{customdata:,} " + t("clients", "customers") + "<extra></extra>"))
    fig.add_hline(y=moy, line=dict(color=T.ROUGE, dash="dot", width=2))
    fig.add_annotation(x=1, xref="paper", y=moy, text=t("moyenne ", "average ") + T.nombre(moy, 1, True) + " pts",
                       showarrow=False, xanchor="right", yanchor="bottom", font=dict(family="Caveat", size=21, color=T.ROUGE))
    fig.update_layout(height=430, title=t(f"Uplift sur la visite selon « {dim_lab.lower()} »",
                                          f"Uplift on visits by “{dim_lab.lower()}”"), yaxis_title=PTS, bargap=.35)
    T.graphique(fig)
    T.postit(t("C'est tout l'intérêt du ciblage", "This is why targeting pays"),
             t("Si l'effet était le même pour tous, l'effet moyen suffirait. Ici, l'e-mail Femmes agit surtout sur les "
               "clients qui achètent déjà des articles femmes : l'envoyer aux autres coûte presque autant pour un gain bien "
               "plus faible.",
               "If the effect were the same for everyone, the average effect would be enough. Here, the women's e-mail "
               "works mostly on customers who already buy women's items: sending it to the others costs almost as much "
               "for a far smaller gain."), bleu=True, large=True)

# ============================================================================= uplift prédit
with onglets[2]:
    st.markdown(t("## Quatre modèles pour prédire l'uplift", "## Four models to predict uplift"))
    up = D.uplifts_test()
    if up is None:
        T.en_attente(t("Section en cours de réalisation (membre 4)", "Section in progress (member 4)"),
                     t("Elle affichera l'uplift prédit par chaque méta-apprenant et leur accord.",
                       "It will show the uplift predicted by each meta-learner and how much they agree."),
                     ["s_learner", "t_learner", "x_learner", "dr_learner"])
    else:
        st.caption(t("Uplifts prédits sur l'échantillon test (30 % des clients des bras e-mail Femmes et aucun e-mail), "
                     "lus dans donnees/uplifts_test.csv produit par le notebook B1.",
                     "Uplifts predicted on the test sample (30% of customers in the women's e-mail and no e-mail arms), "
                     "read from donnees/uplifts_test.csv produced by notebook B1."))
        g, d = st.columns([1.3, 1], gap="large")
        with g:
            fig = go.Figure()
            for k in D.APPRENANTS:
                fig.add_trace(go.Violin(y=up[k] * 100, name=k, line_color=T.COULEURS_APPRENANTS[k],
                                        fillcolor=T.COULEURS_APPRENANTS[k], opacity=.45, box_visible=True,
                                        meanline_visible=True, points=False))
            fig.update_layout(height=430, showlegend=False, yaxis_title=t("uplift prédit (points de %)", "predicted uplift (pp)"),
                              title=t(f"Uplift prédit sur {T.nombre(len(up))} clients test",
                                      f"Predicted uplift on {T.nombre(len(up))} test customers"))
            T.graphique(fig)
        with d:
            corr = up[D.APPRENANTS].corr()
            fig = go.Figure(go.Heatmap(z=corr.values, x=D.APPRENANTS, y=D.APPRENANTS, zmin=0, zmax=1,
                                       colorscale=[[0, T.CARTE], [1, T.ENCRE]],
                                       text=np.round(corr.values, 2), texttemplate="%{text}", showscale=False))
            fig.update_layout(height=430, title=t("Les modèles sont-ils d'accord ?", "Do the models agree?"),
                              yaxis=dict(autorange="reversed"))
            T.graphique(fig)
        par = up.groupby("womens")[D.APPRENANTS].mean().mul(100)
        T.tableau([t("Modèle", "Model"), t("N'achète pas d'articles femmes", "Does not buy women's items"),
                   t("Achète des articles femmes", "Buys women's items")],
                  [[k, T.nombre(par.loc[0, k], 2, True) + " pts", T.nombre(par.loc[1, k], 2, True) + " pts"]
                   for k in D.APPRENANTS], numeriques={1, 2})
        T.note(t("Les quatre modèles retrouvent le même message : les acheteuses d'articles femmes réagissent bien plus.",
                 "All four models find the same message: buyers of women's items respond far more."))
        st.page_link("vues/ciblage.py", label=t("Passer à la décision : qui doit recevoir l'e-mail ?",
                                                 "Go to the decision: who should get the e-mail?"), icon=":material/target:")

T.pied()
