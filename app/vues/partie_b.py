import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

import donnees_app as D
import theme as T

T.entete("Partie B · Cibler",
         "L'A/B test e-mail de Hillstrom",
         "En 2008, 64 000 clients récents d'une enseigne de vente à distance ont été tirés au sort en trois groupes : "
         "e-mail « Hommes », e-mail « Femmes », ou aucun e-mail. On observe ensuite pendant deux semaines qui visite "
         "le site, qui achète, et combien.")

hill = D.hillstrom()
BRAS = {"Mens E-Mail": "E-mail Hommes", "Womens E-Mail": "E-mail Femmes", "No E-Mail": "Aucun e-mail"}
COUL_BRAS = {"E-mail Hommes": T.BLEU, "E-mail Femmes": T.ROSE, "Aucun e-mail": T.GRIS}
hill = hill.assign(bras=hill.segment.map(BRAS))

effectifs = hill.bras.value_counts().reindex(list(BRAS.values()))
p_srm = stats.chisquare(effectifs.values).pvalue
temoin = hill[hill.bras == "Aucun e-mail"]

c1, c2, c3, c4 = st.columns(4)
with c1:
    T.kpi("Clients", f"{len(hill):,}".replace(",", " "), "achat dans les 12 derniers mois")
with c2:
    T.kpi("Visite sans e-mail", f"{temoin.visit.mean():.1%}".replace(".", ","), "taux de base en 2 semaines")
with c3:
    T.kpi("Test SRM", f"p = {p_srm:.2f}".replace(".", ","),
          "répartition conforme au 1/3 prévu" if p_srm > 0.01 else "répartition suspecte !",
          "good" if p_srm > 0.01 else "bad")
with c4:
    T.kpi("Bras comparés", "3", "Hommes · Femmes · aucun")

st.markdown("<br>", unsafe_allow_html=True)
onglets = st.tabs(["① Effet moyen par e-mail", "② Qui réagit ? (hétérogénéité)", "③ Uplift prédit par les modèles"])

# ============================================================================= ① effets moyens
with onglets[0]:
    INDIC = {"visit": ("Visite", "pts", 100), "conversion": ("Achat", "pts", 100), "spend": ("Dépense", "$", 1)}
    lignes = []
    for bras in ["E-mail Hommes", "E-mail Femmes"]:
        g_ = hill[hill.bras == bras]
        for col, (lab, unite, k) in INDIC.items():
            e = D.ecart_welch(g_[col], temoin[col])
            lignes.append({"Bras": bras, "Indicateur": lab, "col": col, "Effet": e["effet"] * k,
                           "Bas": e["bas"] * k, "Haut": e["haut"] * k, "unite": unite,
                           "Base": temoin[col].mean() * k})
    eff = pd.DataFrame(lignes)

    cols = st.columns(3, gap="medium")
    for col_st, (col, (lab, unite, k)) in zip(cols, INDIC.items()):
        d = eff[eff.col == col]
        fig = go.Figure()
        for _, r in d.iterrows():
            fig.add_trace(go.Bar(x=[r.Bras.replace("E-mail ", "")], y=[r.Effet], marker_color=COUL_BRAS[r.Bras],
                                 error_y=dict(type="data", symmetric=False, array=[r.Haut - r.Effet],
                                              arrayminus=[r.Effet - r.Bas], color="#334155", thickness=1.6),
                                 hovertemplate=f"%{{y:+.2f}} {unite}<extra>{r.Bras}</extra>", showlegend=False,
                                 text=[f"{r.Effet:+.2f}".replace(".", ",")], textposition="inside",
                                 insidetextanchor="start", textfont=dict(color="#FFFFFF", size=13)))
        fig.add_hline(y=0, line=dict(color="#CBD5E1"))
        fig.update_layout(height=330, title=f"{lab} · effet vs aucun e-mail",
                          yaxis_title="points de %" if unite == "pts" else "$ par client", bargap=0.45)
        with col_st:
            st.plotly_chart(fig, width="stretch")
    T.encadre("<b>Lecture.</b> Les deux e-mails augmentent nettement les visites, l'e-mail <b>Hommes</b> davantage "
              "que l'e-mail Femmes. Sur l'achat et la dépense, les effets sont plus petits et beaucoup plus incertains : "
              "peu de clients achètent en deux semaines, donc les intervalles sont larges.")
    with st.expander("Pourquoi vérifier le SRM (sample ratio mismatch) ?"):
        st.markdown(f"Si le tirage au sort a fonctionné, chaque bras contient environ un tiers des clients. "
                    f"Effectifs observés : **{', '.join(f'{b} {n:,}' for b, n in effectifs.items())}**".replace(",", " ")
                    + f". Le test du khi-deux donne p = {p_srm:.2f} : aucun signe de problème de répartition, "
                    "on peut faire confiance aux comparaisons.")

# ============================================================================= ② hétérogénéité observée
with onglets[1]:
    st.markdown("### L'effet de l'e-mail dépend du profil du client")
    st.caption("Uplift observé directement sur les données randomisées : taux de visite des clients ayant reçu l'e-mail "
               "moins celui des clients du même groupe qui ne l'ont pas reçu.")
    a, b = st.columns([1, 1.2])
    with a:
        bras_sel = st.radio("E-mail", ["E-mail Femmes", "E-mail Hommes"], horizontal=True)
    with b:
        DIMS = {"Achète des articles femmes": "womens", "Achète des articles hommes": "mens",
                "Nouveau client": "newbie", "Canal d'achat": "channel", "Zone": "zip_code",
                "Dépense passée": "history_segment", "Récence du dernier achat": "recence_grp"}
        dim_lab = st.selectbox("Découper par", list(DIMS))
    dim = DIMS[dim_lab]
    h = hill.assign(recence_grp=pd.cut(hill.recency, [0, 3, 6, 9, 12],
                                       labels=["1-3 mois", "4-6 mois", "7-9 mois", "10-12 mois"]))
    h = h[h.bras.isin([bras_sel, "Aucun e-mail"])]
    lignes = []
    for niv, g_ in h.groupby(dim, observed=True):
        e = D.ecart_welch(g_.loc[g_.bras == bras_sel, "visit"], g_.loc[g_.bras == "Aucun e-mail", "visit"])
        lab = {0: "Non", 1: "Oui"}.get(niv, str(niv)) if dim in ("womens", "mens", "newbie") else str(niv)
        lignes.append({"Groupe": lab, "Uplift": e["effet"] * 100, "Bas": e["bas"] * 100, "Haut": e["haut"] * 100,
                       "n": len(g_)})
    het = pd.DataFrame(lignes)
    moyenne = D.ecart_welch(h.loc[h.bras == bras_sel, "visit"], h.loc[h.bras == "Aucun e-mail", "visit"])["effet"] * 100
    fig = go.Figure(go.Bar(x=het.Groupe, y=het.Uplift, marker_color=COUL_BRAS[bras_sel],
                           error_y=dict(type="data", symmetric=False, array=het.Haut - het.Uplift,
                                        arrayminus=het.Uplift - het.Bas, color="#334155"),
                           customdata=het.n, text=[f"{u:+.1f}".replace(".", ",") for u in het.Uplift], textposition="inside",
                           insidetextanchor="start", textfont=dict(color="#FFFFFF", size=13), hovertemplate="%{x} : %{y:+.2f} pts<br>%{customdata:,} clients<extra></extra>"))
    fig.add_hline(y=moyenne, line=dict(color="#0F172A", dash="dot"), annotation_text=f"moyenne {moyenne:+.1f} pts",
                  annotation_position="top left")
    fig.update_layout(height=420, title=f"Uplift sur la visite selon « {dim_lab} » ({bras_sel})",
                      yaxis_title="points de %", bargap=0.35)
    st.plotly_chart(fig, width="stretch")
    T.encadre("<b>C'est tout l'intérêt du ciblage.</b> Si l'effet était le même pour tout le monde, il suffirait de "
              "l'effet moyen. Ici, l'e-mail Femmes agit surtout sur les clients qui achètent déjà des articles femmes : "
              "envoyer l'e-mail aux autres coûte presque autant pour un gain bien plus faible.", "ok")

# ============================================================================= ③ uplift prédit
with onglets[2]:
    st.markdown("### Quatre méta-apprenants pour prédire l'uplift de chaque client")
    up = D.uplifts_test()
    if up is None:
        T.en_attente("S'active quand le notebook B1 (membre 4) a produit donnees/uplifts_test.csv",
                     "Affichera la distribution de l'uplift prédit par chaque modèle et leur accord.",
                     ["s_learner", "t_learner", "x_learner", "dr_learner"])
    else:
        g, d = st.columns([1.3, 1], gap="large")
        with g:
            fig = go.Figure()
            for k in D.APPRENANTS:
                fig.add_trace(go.Violin(y=up[k] * 100, name=k, line_color=T.COULEURS_APPRENANTS[k],
                                        fillcolor=T.COULEURS_APPRENANTS[k], opacity=.55, box_visible=True,
                                        meanline_visible=True, points=False))
            fig.update_layout(height=420, showlegend=False, yaxis_title="uplift prédit (points de %)",
                              title=f"Uplift prédit sur l'échantillon test ({len(up):,} clients)".replace(",", " "))
            st.plotly_chart(fig, width="stretch")
        with d:
            corr = up[D.APPRENANTS].corr()
            fig = go.Figure(go.Heatmap(z=corr.values, x=D.APPRENANTS, y=D.APPRENANTS, zmin=0, zmax=1,
                                       colorscale=[[0, "#EEF2FF"], [1, "#4F46E5"]], text=np.round(corr.values, 2),
                                       texttemplate="%{text}", showscale=False))
            fig.update_layout(height=420, title="Accord entre les modèles (corrélation)",
                              yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig, width="stretch")
        par = up.groupby("womens")[D.APPRENANTS].mean().mul(100).T
        par.columns = ["N'achète pas d'articles femmes", "Achète des articles femmes"]
        st.dataframe(par.map(lambda v: f"{v:+.2f} pts".replace(".", ",")), width="stretch")
        T.encadre("<b>S</b> : un seul modèle avec le traitement en variable · <b>T</b> : un modèle par groupe · "
                  "<b>X</b> : effets imputés croisés · <b>DR</b> : pseudo-résultat doublement robuste. "
                  "Tous retrouvent que les acheteuses d'articles femmes réagissent le plus. "
                  "Les détails sont dans « Méthodes expliquées ».")
        st.page_link("vues/ciblage.py", label="Passer au ciblage et à la décision", icon=":material/arrow_forward:")

T.pied()
