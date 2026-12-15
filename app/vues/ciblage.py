import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import dessins as S
import donnees_app as D
import theme as T

cp = D.cp
T.titre_page("Partie B. Décider",
             "Qui doit recevoir l'e-mail ?",
             "Envoyer un e-mail coûte : envoi, lassitude, désabonnements. On ne l'envoie qu'aux clients qu'il fait "
             "réellement changer d'avis. Réglez la valeur d'une visite et le coût d'un e-mail, et regardez partir le courrier.")

up = D.uplifts_test()
manque = D.manquantes(["courbe_qini", "valeur_politique", "uplift_par_decile"])
if up is None or manque:
    T.en_attente("Section en cours de réalisation",
                 "Elle s'appuie sur les uplifts prédits par le notebook B1 (membre 4).", manque or ["donnees/uplifts_test.csv"])
    st.stop()

tt, yt = up["t"].values, up["y"].values
scores = {k: up[k].values for k in D.APPRENANTS}
scores["Règle métier"] = up["womens"].values + up["history"].values / 1e5


@st.cache_data(show_spinner=False)
def qini(nom: str, score: np.ndarray, y: np.ndarray, t: np.ndarray):
    x, q = cp.courbe_qini(score, y, t)
    return x, q, cp.coefficient_qini(x, q)


coefs = {nom: qini(nom, s, yt, tt)[2] for nom, s in scores.items()}
meilleur = max(D.APPRENANTS, key=lambda k: coefs[k])

# ----------------------------------------------------------------------------- simulateur : en premier, c'est le cœur de la page
st.markdown("## La salle du courrier")
a, b, c = st.columns(3)
with a:
    valeur = st.slider("Marge espérée par visite ($)", 0.10, 2.00, 0.60, 0.05)
with b:
    cout = st.slider("Coût d'un e-mail ($)", 0.00, 0.15, 0.02, 0.005, format="%.3f")
with c:
    modele = st.selectbox("Modèle d'uplift", D.APPRENANTS, index=D.APPRENANTS.index(meilleur))
seuil = cout / valeur
fr = lambda x, n: f"{x:.{n}f}".replace(".", ",")
T.note(f"On envoie si l'uplift prédit × {fr(valeur, 2)} $ dépasse {fr(cout, 3)} $, soit plus de {fr(seuil * 100, 1)} points "
       "de visite gagnés.")

rng = np.random.default_rng(11)
echantillon = rng.choice(len(up), size=300, replace=False)
S.anim_courrier(scores[modele][echantillon], up["womens"].values[echantillon], seuil)


def v(envoyer):
    return cp.valeur_politique(np.asarray(envoyer, float), yt, tt, valeur, cout)


pol = {"Envoyer à tous": np.ones(len(up)), "N'envoyer à personne": np.zeros(len(up)),
       "Règle métier (acheteuses femmes)": (up["womens"].values == 1).astype(float),
       f"Modèle {modele}": (scores[modele] > seuil).astype(float)}
vals = {k: v(e) * 1e5 for k, e in pol.items()}
k_mod = f"Modèle {modele}"
g_tous = vals[k_mod] - vals["Envoyer à tous"]
g_regle = vals[k_mod] - vals["Règle métier (acheteuses femmes)"]
T.chiffres([(T.fmt_dollars(vals[k_mod]), "de marge pour 100 000 clients avec ce ciblage",
             f"{pol[k_mod].mean():.0%} des clients reçoivent l'e-mail".replace(".", ",")),
            (T.fmt_dollars(g_tous, True), "par rapport à « envoyer à tous »", ""),
            (T.fmt_dollars(g_regle, True), "par rapport à la règle métier",
             "la règle simple fait mieux" if g_regle < 0 else "le modèle fait mieux")],
           [T.STABILO, T.STABILO_VERT if g_tous >= 0 else T.STABILO_ROSE, T.STABILO_VERT if g_regle >= 0 else T.STABILO_ROSE])

g, d = st.columns([1.35, 1], gap="large")
with g:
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
                                           dash="dash" if nom == "Règle métier" else "solid", shape="spline"),
                                 hovertemplate="%{x:.0f} % ciblés : %{y:,.0f} $<extra>" + nom + "</extra>"))
        if nom == modele:
            i = int(courbe.argmax())
            T.note_graphique(fig, parts[i] * 100, courbe[i], f"le meilleur dosage :<br>{parts[i]:.0%} des clients",
                             ax=60, ay=60)
    fig.update_layout(height=430, title="Marge selon la part de clients ciblés",
                      xaxis_title="Part des clients ciblés, des plus réceptifs aux moins réceptifs (%)",
                      yaxis_title="Marge pour 100 000 clients ($)")
    st.plotly_chart(fig, width="stretch")
with d:
    tab = pd.DataFrame({"Politique": list(vals), "Marge": list(vals.values()),
                        "Ciblés": [e.mean() for e in pol.values()]}).sort_values("Marge")
    coul = [T.ENCRE if k == k_mod else (T.ROUGE if "Règle" in k else "#D5D9E6") for k in tab.Politique]
    fig = go.Figure(go.Bar(x=tab.Marge, y=tab.Politique, orientation="h", marker_color=coul,
                           marker_line=dict(color=T.TEXTE, width=1),
                           text=[f"{T.fmt_dollars(m)} ({c:.0%})" for m, c in zip(tab.Marge, tab.Ciblés)],
                           textposition="outside", cliponaxis=False, textfont=dict(size=11)))
    fig.update_layout(height=430, title="Les quatre politiques", xaxis=dict(range=[0, tab.Marge.max() * 1.7]),
                      xaxis_title="Marge pour 100 000 clients ($)", showlegend=False)
    st.plotly_chart(fig, width="stretch")
T.postit("À observer", "Quand le coût de l'e-mail augmente, le seuil monte, moins d'enveloppes partent et l'écart avec « envoyer à "
         "tous » se creuse. C'est quand l'e-mail coûte cher que le ciblage par uplift rapporte le plus.", large=True)

# ----------------------------------------------------------------------------- les quatre profils
st.markdown("## Qui cherche-t-on ?")
q = st.columns(4, gap="medium")
profils = [("Les persuadables", "viennent seulement s'ils reçoivent l'e-mail. Ce sont eux qu'on cible.", T.STABILO_VERT),
           ("Les acquis", "viennent de toute façon : l'e-mail est un coût pour rien.", T.POSTIT),
           ("Les indifférents", "ne viennent jamais, e-mail ou pas.", T.POSTIT_BLEU),
           ("Les contrariés", "venaient, mais l'e-mail les fait fuir. À éviter.", T.STABILO_ROSE)]
for col, (n, d_, fond) in zip(q, profils):
    with col:
        st.markdown(f'<div class="postit" style="background:{fond};transform:rotate({np.random.default_rng(len(n)).uniform(-2, 2):.1f}deg)">'
                    f'<div class="tete">{n}</div>{d_}</div>', unsafe_allow_html=True)
T.note("Cibler les meilleurs acheteurs revient souvent à cibler les acquis : on cible l'effet de l'e-mail, pas le niveau "
       "d'achat.", rouge=True)

# ----------------------------------------------------------------------------- Qini et calibration
st.markdown("## Quel modèle trie le mieux les clients ?")
onglets = st.tabs(["Courbes de Qini", "Calibration"])
with onglets[0]:
    fig = go.Figure()
    for nom, s in scores.items():
        x, q_, c_ = qini(nom, s, yt, tt)
        pas = max(1, len(x) // 600)
        fig.add_trace(go.Scatter(x=x[::pas] * 100, y=q_[::pas], name=f"{nom} ({c_:.1f})".replace(".", ","), mode="lines",
                                 line=dict(color=T.COULEURS_APPRENANTS[nom], width=2.6,
                                           dash="dash" if nom == "Règle métier" else "solid"),
                                 hovertemplate="%{x:.0f} % ciblés : %{y:.0f} visites en plus<extra>" + nom + "</extra>"))
    fig.add_trace(go.Scatter(x=[0, 100], y=[0, q_[-1]], name="Au hasard", mode="lines",
                             line=dict(color=T.TEXTE, dash="dot", width=1.5)))
    T.note_graphique(fig, 70, q_[-1] * .7, "envoyer au hasard", ax=40, ay=50)
    fig.update_layout(height=460, title="Visites gagnées en ciblant d'abord les clients les mieux classés",
                      xaxis_title="Part des clients ciblés (%)", yaxis_title="Visites supplémentaires")
    st.plotly_chart(fig, width="stretch")
    rang = sorted(coefs, key=coefs.get, reverse=True)
    T.postit("Le verdict",
             f"Le meilleur tri vient du <b>{rang[0]}</b> (coefficient de Qini {fr(coefs[rang[0]], 1)}). La règle métier "
             f"arrive <b>{rang.index('Règle métier') + 1}<sup>e</sup></b> sur 5 : quand l'effet passe surtout par une "
             "variable déjà connue, une règle simple rivalise avec le ML causal.", bleu=True, large=True)
with onglets[1]:
    choix = st.segmented_control("Modèle", D.APPRENANTS, default=meilleur) or meilleur
    cal = cp.uplift_par_decile(scores[choix], yt, tt)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=cal.decile, y=cal.uplift_predit * 100, name="prédit", marker_color=T.COULEURS_APPRENANTS[choix]))
    fig.add_trace(go.Scatter(x=cal.decile, y=cal.uplift_observe * 100, name="observé", mode="markers+lines",
                             marker=dict(size=11, color=T.ROUGE, symbol="x-thin", line=dict(width=3, color=T.ROUGE)),
                             line=dict(color=T.ROUGE, width=1.5, dash="dot")))
    fig.add_hline(y=0, line=dict(color=T.TEXTE, width=1))
    fig.update_layout(height=430, title=f"Prédit ou observé, décile par décile ({choix})",
                      xaxis=dict(title="Décile de score (1 = jugés les plus réceptifs)", dtick=1),
                      yaxis_title="Uplift sur la visite (points de %)")
    st.plotly_chart(fig, width="stretch")
    T.note("Chaque décile ne compte qu'environ 1 300 clients : les croix rouges (observé) sont bruitées, c'est normal.")
with st.expander("Définitions : courbe de Qini et valeur d'une politique"):
    st.latex(r"Q(k)=Y_T(k)-Y_C(k)\,\frac{N_T(k)}{N_C(k)}")
    st.markdown("Parmi les k clients les mieux classés : Y<sub>T</sub>, Y<sub>C</sub> visites cumulées chez ceux qui ont reçu "
                "l'e-mail et chez les autres, N<sub>T</sub>, N<sub>C</sub> leurs effectifs. Le coefficient de Qini est l'aire "
                "entre cette courbe et la diagonale du ciblage au hasard.", unsafe_allow_html=True)
    st.latex(r"V(\pi)=0{,}60\cdot\frac1n\sum_i\Big[\pi_i\frac{T_iY_i}{e}+(1-\pi_i)\frac{(1-T_i)Y_i}{1-e}\Big]-0{,}02\cdot\bar\pi")
    st.markdown("Valeur d'une politique d'envoi π, estimée sur l'échantillon test tiré au sort (e = part des clients "
                "ayant reçu l'e-mail).")

T.pied()
