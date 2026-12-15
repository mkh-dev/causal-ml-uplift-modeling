import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import donnees_app as D
import theme as T

cp = D.cp
T.entete("Partie B · Décider",
         "Ciblage et décision",
         "On n'envoie l'e-mail qu'aux clients qu'il fait réellement changer d'avis. Quel modèle les repère le mieux, "
         "et combien rapporte chaque politique d'envoi ? Réglez vous-même la valeur d'une visite et le coût d'un e-mail.")

up = D.uplifts_test()
manque = D.manquantes(["courbe_qini", "valeur_politique", "uplift_par_decile"])
if up is None or manque:
    T.en_attente("Cette page a besoin des uplifts prédits (notebook B1) et des fonctions du membre 5",
                 "Lancez le notebook B1 pour produire donnees/uplifts_test.csv.",
                 manque or ["donnees/uplifts_test.csv"])
    st.stop()

tt, yt = up["t"].values, up["y"].values
scores = {k: up[k].values for k in D.APPRENANTS}
scores["Règle métier"] = up["womens"].values + up["history"].values / 1e5

# ----------------------------------------------------------------------------- les 4 profils
with st.expander("Rappel : qui cherche-t-on à cibler ?", expanded=False):
    q = st.columns(4)
    profils = [("Persuadables", "viennent seulement s'ils reçoivent l'e-mail", "À cibler", T.VERT),
               ("Acquis", "viennent de toute façon", "E-mail inutile", T.GRIS),
               ("Indifférents", "ne viennent jamais", "E-mail inutile", T.GRIS),
               ("Contre-productifs", "viennent, sauf s'ils reçoivent l'e-mail", "À éviter", T.ROUGE)]
    for c, (n, d, v, coul) in zip(q, profils):
        with c:
            T.carte(v, n, d, coul)
    st.caption("Cibler les clients qui achètent le plus revient souvent à cibler les « acquis » : on cible l'effet, pas le niveau.")

onglets = st.tabs(["① Quel modèle classe le mieux ?", "② Les prédictions sont-elles fiables ?", "③ Simulateur de décision"])

# ============================================================================= ① Qini
@st.cache_data(show_spinner=False)
def qini(_scores_cle: str, score: np.ndarray, y: np.ndarray, t: np.ndarray):
    x, q = cp.courbe_qini(score, y, t)
    return x, q, cp.coefficient_qini(x, q)


with onglets[0]:
    fig = go.Figure()
    coefs = {}
    for nom, s in scores.items():
        x, q, c = qini(nom, s, yt, tt)
        coefs[nom] = c
        pas = max(1, len(x) // 600)
        fig.add_trace(go.Scatter(x=x[::pas] * 100, y=q[::pas], name=f"{nom}", mode="lines",
                                 line=dict(color=T.COULEURS_APPRENANTS[nom], width=3 if nom != "Règle métier" else 2.4,
                                           dash="dash" if nom == "Règle métier" else "solid"),
                                 hovertemplate="%{x:.0f} % ciblés → %{y:.0f} visites en plus<extra>" + nom + "</extra>"))
    fig.add_trace(go.Scatter(x=[0, 100], y=[0, q[-1]], name="Hasard", mode="lines",
                             line=dict(color="#0F172A", dash="dot", width=1.5)))
    fig.update_layout(height=460, title="Courbes de Qini sur l'échantillon test",
                      xaxis_title="Part des clients ciblés (%)", yaxis_title="Visites supplémentaires (cumul)")
    g, d = st.columns([2.1, 1], gap="large")
    with g:
        st.plotly_chart(fig, width="stretch")
    with d:
        st.markdown("#### Coefficient de Qini")
        st.caption("Aire entre la courbe et la diagonale du hasard. Plus c'est grand, mieux le modèle trie.")
        tab = pd.Series(coefs).sort_values(ascending=False)
        meilleur = tab.index[0]
        for nom, v in tab.items():
            largeur = max(4, v / tab.max() * 100)
            st.markdown(
                f"<div style='margin:8px 0'><div style='display:flex;justify-content:space-between;font-size:.9rem'>"
                f"<span><span class='legend-dot' style='background:{T.COULEURS_APPRENANTS[nom]}'></span><b>{nom}</b></span>"
                f"<span style='font-weight:700'>{v:.1f}</span></div><div style='height:8px;background:#EEF2F7;"
                f"border-radius:6px;margin-top:4px'><div style='width:{largeur:.0f}%;height:8px;border-radius:6px;"
                f"background:{T.COULEURS_APPRENANTS[nom]}'></div></div></div>", unsafe_allow_html=True)
        regle_rang = list(tab.index).index("Règle métier") + 1
        T.encadre(f"Meilleur classement : <b>{meilleur}</b>. La règle métier arrive <b>{regle_rang}<sup>e</sup></b> "
                  "sur 5 : une règle simple peut rivaliser avec le ML causal quand l'effet passe surtout par une variable connue.",
                  "info")

# ============================================================================= ② calibration
with onglets[1]:
    choix = st.segmented_control("Modèle", D.APPRENANTS, default=max(D.APPRENANTS, key=lambda k: coefs[k]))
    choix = choix or D.APPRENANTS[0]
    cal = cp.uplift_par_decile(scores[choix], yt, tt)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=cal.decile, y=cal.uplift_predit * 100, name="Uplift prédit",
                         marker_color=T.COULEURS_APPRENANTS[choix]))
    fig.add_trace(go.Bar(x=cal.decile, y=cal.uplift_observe * 100, name="Uplift observé", marker_color="#CBD5E1"))
    fig.add_hline(y=0, line=dict(color="#94A3B8"))
    fig.update_layout(height=430, barmode="group", title=f"Calibration par décile · {choix}",
                      xaxis=dict(title="Décile de score (1 = clients jugés les plus réceptifs)", dtick=1),
                      yaxis_title="Uplift sur la visite (points de %)")
    st.plotly_chart(fig, width="stretch")
    T.encadre("<b>Lecture.</b> Un bon modèle a des barres grises (observé) qui décroissent avec le décile, comme les "
              "barres colorées (prédit). Les écarts d'un décile à l'autre sont normaux : chaque décile ne compte qu'environ "
              "1 300 clients, l'uplift observé y est donc bruité.")

# ============================================================================= ③ simulateur
with onglets[2]:
    st.markdown("#### Réglez les hypothèses économiques")
    a, b, c = st.columns(3)
    with a:
        valeur = st.slider("Marge espérée par visite ($)", 0.10, 2.00, 0.60, 0.05)
    with b:
        cout = st.slider("Coût d'un e-mail ($)", 0.00, 0.15, 0.02, 0.005, format="%.3f",
                         help="Envoi + risque de désabonnement.")
    with c:
        modele = st.selectbox("Modèle d'uplift", D.APPRENANTS,
                              index=D.APPRENANTS.index(max(D.APPRENANTS, key=lambda k: coefs[k])))
    seuil = cout / valeur
    fr = lambda x, n: f"{x:.{n}f}".replace(".", ",")
    st.caption(f"Règle de décision : envoyer si uplift prédit × {fr(valeur, 2)} \\$ > {fr(cout, 3)} \\$, "
               f"soit un uplift supérieur à **{fr(seuil * 100, 1)} points** de visite.")

    def v(envoyer):
        return cp.valeur_politique(np.asarray(envoyer, float), yt, tt, valeur, cout)

    pol = {"Envoyer à tous": np.ones(len(up)), "N'envoyer à personne": np.zeros(len(up)),
           "Règle métier (acheteuses femmes)": (up["womens"].values == 1).astype(float),
           f"Modèle : {modele}": (scores[modele] > seuil).astype(float)}
    vals = {k: v(e) * 1e5 for k, e in pol.items()}
    ref_tous = vals["Envoyer à tous"]
    k_mod = f"Modèle : {modele}"

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        T.kpi("Clients ciblés par le modèle", f"{pol[k_mod].mean():.0%}", f"{int(pol[k_mod].sum()):,} sur {len(up):,}".replace(",", " "), "indigo")
    with m2:
        T.kpi("Marge pour 100 000 clients", T.fmt_dollars(vals[k_mod]), "politique du modèle")
    with m3:
        g_ = vals[k_mod] - ref_tous
        T.kpi("Gain vs envoyer à tous", T.fmt_dollars(g_, True), "pour 100 000 clients", "good" if g_ >= 0 else "bad")
    with m4:
        g2 = vals[k_mod] - vals["Règle métier (acheteuses femmes)"]
        T.kpi("Gain vs règle métier", T.fmt_dollars(g2, True), "pour 100 000 clients", "good" if g2 >= 0 else "bad")

    g, d = st.columns([1.35, 1], gap="large")
    with g:
        # marge en fonction de la part ciblée, en suivant chaque classement
        parts = np.linspace(0, 1, 41)
        fig = go.Figure()
        for nom in [modele, "Règle métier"]:
            ordre = np.argsort(-scores[nom], kind="stable")
            courbe = []
            for p in parts:
                env = np.zeros(len(up))
                env[ordre[:int(round(p * len(up)))]] = 1
                courbe.append(v(env) * 1e5)
            courbe = np.array(courbe)
            fig.add_trace(go.Scatter(x=parts * 100, y=courbe, name=nom, mode="lines",
                                     line=dict(color=T.COULEURS_APPRENANTS[nom], width=3,
                                               dash="dash" if nom == "Règle métier" else "solid"),
                                     hovertemplate="%{x:.0f} % ciblés → %{y:,.0f} $<extra>" + nom + "</extra>"))
            i = int(courbe.argmax())
            fig.add_trace(go.Scatter(x=[parts[i] * 100], y=[courbe[i]], mode="markers", showlegend=False,
                                     marker=dict(size=12, color=T.COULEURS_APPRENANTS[nom], line=dict(color="#FFF", width=2)),
                                     hovertemplate=f"Optimum : %{{x:.0f}} % ciblés, %{{y:,.0f}} $<extra>{nom}</extra>"))
        fig.update_layout(height=420, title="Marge selon la part de clients ciblés (pour 100 000 clients)",
                          xaxis_title="Part des clients ciblés, des mieux classés aux moins bien classés (%)",
                          yaxis_title="Marge nette ($)")
        st.plotly_chart(fig, width="stretch")
    with d:
        tab = pd.DataFrame({"Politique": list(vals), "Marge ($)": list(vals.values()),
                            "Ciblés": [e.mean() for e in pol.values()]}).sort_values("Marge ($)")
        coul = [T.INDIGO if k == k_mod else ("#475569" if "Règle" in k else "#CBD5E1") for k in tab.Politique]
        fig = go.Figure(go.Bar(x=tab["Marge ($)"], y=tab.Politique, orientation="h", marker_color=coul,
                               text=[f"{T.fmt_dollars(m)} · {c:.0%}" for m, c in zip(tab["Marge ($)"], tab.Ciblés)],
                               textposition="outside", cliponaxis=False, textfont=dict(size=11)))
        fig.update_layout(height=420, title="Comparaison des politiques", xaxis_title="Marge pour 100 000 clients ($)",
                          xaxis=dict(range=[0, tab["Marge ($)"].max() * 1.75]), showlegend=False)
        st.plotly_chart(fig, width="stretch")
    T.encadre("<b>Essayez :</b> augmentez le coût de l'e-mail. Le seuil monte, le modèle cible moins de clients, et "
              "l'écart avec « envoyer à tous » se creuse. C'est là que le ciblage par uplift rapporte le plus. "
              "Les marges sont estimées sur l'échantillon test randomisé, par pondération (aucun client n'est vu deux fois).",
              "ok")

T.pied()
