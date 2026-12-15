import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import dessins as S
import donnees_app as D
import theme as T

t = T.t
cp = D.cp
REGLE = "Règle métier"
NOM = {k: k for k in D.APPRENANTS} | {REGLE: t("Règle métier", "Business rule")}

T.titre_page(t("Partie B. Décider", "Part B. Deciding"),
             t("Qui doit recevoir l'e-mail ?", "Who should get the e-mail?"),
             t("Envoyer un e-mail coûte : envoi, lassitude, désabonnements. On ne l'envoie qu'aux clients qu'il fait "
               "réellement changer d'avis. Réglez la valeur d'une visite et le coût d'un e-mail, et regardez partir le courrier.",
               "Sending an e-mail has a cost: delivery, fatigue, unsubscribes. We only send it to customers it actually "
               "persuades. Set the value of a visit and the cost of an e-mail, and watch the mail go out."))

up = D.uplifts_test()
manque = D.manquantes(["courbe_qini", "valeur_politique", "uplift_par_decile"])
if up is None or manque:
    T.en_attente(t("Section en cours de réalisation", "Section in progress"),
                 t("Elle s'appuie sur les uplifts prédits par le notebook B1 (membre 4).",
                   "It relies on the uplifts predicted by notebook B1 (member 4)."), manque or ["donnees/uplifts_test.csv"])
    st.stop()

tt, yt = up["t"].values, up["y"].values
scores = {k: up[k].values for k in D.APPRENANTS}
scores[REGLE] = up["womens"].values + up["history"].values / 1e5


@st.cache_data(show_spinner=False)
def qini(nom: str, score: np.ndarray, y: np.ndarray, t_: np.ndarray):
    x, q = cp.courbe_qini(score, y, t_)
    return x, q, cp.coefficient_qini(x, q)


coefs = {nom: qini(nom, s, yt, tt)[2] for nom, s in scores.items()}
meilleur = max(D.APPRENANTS, key=lambda k: coefs[k])

# ----------------------------------------------------------------------------- la salle du courrier
st.markdown(t("## La salle du courrier", "## The mail room"))
a, b, c = st.columns(3)
with a:
    valeur = st.slider(t("Marge espérée par visite ($)", "Expected margin per visit ($)"), 0.10, 2.00, 0.60, 0.05)
with b:
    cout = st.slider(t("Coût d'un e-mail ($)", "Cost of one e-mail ($)"), 0.00, 0.15, 0.02, 0.005, format="%.3f")
with c:
    modele = st.selectbox(t("Modèle d'uplift", "Uplift model"), D.APPRENANTS, index=D.APPRENANTS.index(meilleur))
seuil = cout / valeur
T.note(t(f"On envoie si l'uplift prédit × {T.nombre(valeur, 2)} $ dépasse {T.nombre(cout, 3)} $, soit plus de "
         f"{T.nombre(seuil * 100, 1)} points de visite gagnés.",
         f"Send if predicted uplift × ${T.nombre(valeur, 2)} exceeds ${T.nombre(cout, 3)}, i.e. more than "
         f"{T.nombre(seuil * 100, 1)} visit points gained."))

rng = np.random.default_rng(11)
echantillon = rng.choice(len(up), size=300, replace=False)
S.anim_courrier(scores[modele][echantillon], up["womens"].values[echantillon], seuil)


def v(envoyer):
    return cp.valeur_politique(np.asarray(envoyer, float), yt, tt, valeur, cout)


TOUS, PERSONNE = t("Envoyer à tous", "Send to everyone"), t("N'envoyer à personne", "Send to no one")
P_REGLE, P_MOD = t("Règle métier", "Business rule"), t(f"Modèle {modele}", f"{modele} model")
pol = {TOUS: np.ones(len(up)), PERSONNE: np.zeros(len(up)),
       P_REGLE: (up["womens"].values == 1).astype(float), P_MOD: (scores[modele] > seuil).astype(float)}
vals = {k: v(e) * 1e5 for k, e in pol.items()}
g_tous = vals[P_MOD] - vals[TOUS]
g_regle = vals[P_MOD] - vals[P_REGLE]
T.chiffres([(T.fmt_dollars(vals[P_MOD]), t("de marge pour 100 000 clients avec ce ciblage", "margin per 100,000 customers with this targeting"),
             t(f"{T.pourcent(pol[P_MOD].mean())} des clients reçoivent l'e-mail", f"{T.pourcent(pol[P_MOD].mean())} of customers get the e-mail")),
            (T.fmt_dollars(g_tous, True), t("par rapport à « envoyer à tous »", "compared with “send to everyone”"), ""),
            (T.fmt_dollars(g_regle, True), t("par rapport à la règle métier", "compared with the business rule"),
             t("la règle simple fait mieux", "the simple rule does better") if g_regle < 0 else t("le modèle fait mieux", "the model does better"))],
           [T.STABILO, T.STABILO_VERT if g_tous >= 0 else T.STABILO_ROSE, T.STABILO_VERT if g_regle >= 0 else T.STABILO_ROSE])

g, d = st.columns([1.35, 1], gap="large")
with g:
    parts = np.linspace(0, 1, 41)
    fig = go.Figure()
    for nom in [modele, REGLE]:
        ordre = np.argsort(-scores[nom], kind="stable")
        courbe = []
        for p in parts:
            env = np.zeros(len(up))
            env[ordre[:int(round(p * len(up)))]] = 1
            courbe.append(v(env) * 1e5)
        courbe = np.array(courbe)
        fig.add_trace(go.Scatter(x=parts * 100, y=courbe, name=NOM[nom], mode="lines",
                                 line=dict(color=T.COULEURS_APPRENANTS[nom], width=3,
                                           dash="dash" if nom == REGLE else "solid", shape="spline"),
                                 hovertemplate="%{x:.0f} % : %{y:,.0f} $<extra>" + NOM[nom] + "</extra>"))
        if nom == modele:
            i = int(courbe.argmax())
            T.note_graphique(fig, parts[i] * 100, courbe[i],
                             t(f"le meilleur dosage :<br>{T.pourcent(parts[i])} des clients",
                               f"the sweet spot:<br>{T.pourcent(parts[i])} of customers"), ax=60, ay=60)
    fig.update_layout(height=430, title=t("Marge selon la part de clients ciblés", "Margin by share of customers targeted"),
                      xaxis_title=t("Part des clients ciblés, des plus réceptifs aux moins réceptifs (%)",
                                    "Share of customers targeted, most to least responsive (%)"),
                      yaxis_title=t("Marge pour 100 000 clients ($)", "Margin per 100,000 customers ($)"))
    T.graphique(fig)
with d:
    tab = pd.DataFrame({"Politique": list(vals), "Marge": list(vals.values()),
                        "Ciblés": [e.mean() for e in pol.values()]}).sort_values("Marge")
    coul = [T.ENCRE if k == P_MOD else (T.ROUGE if k == P_REGLE else T.CRAYON) for k in tab.Politique]
    fig = go.Figure(go.Bar(x=tab.Marge, y=tab.Politique, orientation="h", marker_color=coul,
                           marker_line=dict(color=T.TEXTE, width=1),
                           text=[T.fmt_dollars(m) for m in tab.Marge],
                           customdata=[T.pourcent(c) for c in tab.Ciblés],
                           hovertemplate="%{y} : %{x:,.0f} $ (%{customdata})<extra></extra>",
                           textposition="outside", cliponaxis=False, textfont=dict(size=11, color=T.TEXTE)))
    fig.update_layout(height=430, title=t("Les quatre politiques", "The four policies"),
                      xaxis=dict(range=[0, tab.Marge.max() * 1.45]),
                      xaxis_title=t("Marge pour 100 000 clients ($)", "Margin per 100,000 customers ($)"), showlegend=False)
    T.graphique(fig)
T.postit(t("À observer", "Worth noticing"),
         t("Quand le coût de l'e-mail augmente, le seuil monte, moins d'enveloppes partent et l'écart avec « envoyer à "
           "tous » se creuse. C'est quand l'e-mail coûte cher que le ciblage par uplift rapporte le plus.",
           "As the e-mail cost rises, the threshold goes up, fewer envelopes go out and the gap with “send to everyone” "
           "widens. Uplift targeting pays off most when e-mails are expensive."), large=True)

# ----------------------------------------------------------------------------- les quatre profils
st.markdown(t("## Qui cherche-t-on ?", "## Who are we looking for?"))
q = st.columns(4, gap="medium")
profils = [(t("Les persuadables", "Persuadables"),
            t("viennent seulement s'ils reçoivent l'e-mail. Ce sont eux qu'on cible.",
              "come only if they get the e-mail. These are the ones we target."), T.STABILO_VERT, "#A8E6C1"),
           (t("Les acquis", "Sure things"), t("viennent de toute façon : l'e-mail est un coût pour rien.",
                                             "come anyway: the e-mail is a wasted cost."), T.POSTIT, T.POSTIT),
           (t("Les indifférents", "Lost causes"), t("ne viennent jamais, e-mail ou pas.", "never come, e-mail or not."),
            T.POSTIT_BLEU, T.POSTIT_BLEU),
           (t("Les contrariés", "Sleeping dogs"), t("venaient, mais l'e-mail les fait fuir. À éviter.",
                                                   "would come, but the e-mail drives them away. Avoid."), T.STABILO_ROSE, "#FFB8CB")]
for col, (n, d_, _, fond) in zip(q, profils):
    with col:
        angle = np.random.default_rng(len(n)).uniform(-2, 2)
        st.markdown(f'<div class="postit" style="background:{fond};transform:rotate({angle:.1f}deg)">'
                    f'<div class="tete">{n}</div>{d_}</div>', unsafe_allow_html=True)
T.note(t("Cibler les meilleurs acheteurs revient souvent à cibler les acquis : on cible l'effet de l'e-mail, pas le niveau "
         "d'achat.", "Targeting the best buyers often means targeting the sure things: we target the e-mail's effect, "
                     "not the purchase level."), rouge=True)

# ----------------------------------------------------------------------------- Qini et calibration
st.markdown(t("## Quel modèle trie le mieux les clients ?", "## Which model ranks customers best?"))
onglets = st.tabs([t("Courbes de Qini", "Qini curves"), t("Calibration", "Calibration")])
with onglets[0]:
    fig = go.Figure()
    for nom, s in scores.items():
        x, q_, c_ = qini(nom, s, yt, tt)
        pas = max(1, len(x) // 600)
        fig.add_trace(go.Scatter(x=x[::pas] * 100, y=q_[::pas], name=f"{NOM[nom]} ({T.nombre(c_, 1)})", mode="lines",
                                 line=dict(color=T.COULEURS_APPRENANTS[nom], width=2.6, dash="dash" if nom == REGLE else "solid"),
                                 hovertemplate="%{x:.0f} % : %{y:.0f}<extra>" + NOM[nom] + "</extra>"))
    fig.add_trace(go.Scatter(x=[0, 100], y=[0, q_[-1]], name=t("Au hasard", "Random"), mode="lines",
                             line=dict(color=T.TEXTE, dash="dot", width=1.5)))
    T.note_graphique(fig, 70, q_[-1] * .7, t("envoyer au hasard", "random targeting"), ax=40, ay=50)
    fig.update_layout(height=460, title=t("Visites gagnées en ciblant d'abord les clients les mieux classés",
                                          "Visits gained by targeting the best-ranked customers first"),
                      xaxis_title=t("Part des clients ciblés (%)", "Share of customers targeted (%)"),
                      yaxis_title=t("Visites supplémentaires", "Extra visits"))
    T.graphique(fig)
    rang = sorted(coefs, key=coefs.get, reverse=True)
    pos = rang.index(REGLE) + 1
    T.postit(t("Le verdict", "The verdict"),
             t(f"Le meilleur tri vient du <b>{rang[0]}</b> (coefficient de Qini {T.nombre(coefs[rang[0]], 1)}). La règle "
               f"métier arrive <b>{pos}<sup>e</sup></b> sur 5 : quand l'effet passe surtout par une variable déjà connue, "
               "une règle simple rivalise avec le ML causal.",
               f"The best ranking comes from the <b>{rang[0]}</b> (Qini coefficient {T.nombre(coefs[rang[0]], 1)}). The "
               f"business rule ranks <b>#{pos}</b> of 5: when the effect runs mostly through a variable we already know, "
               "a simple rule rivals causal ML."), bleu=True, large=True)
with onglets[1]:
    choix = st.segmented_control(t("Modèle", "Model"), D.APPRENANTS, default=meilleur) or meilleur
    cal = cp.uplift_par_decile(scores[choix], yt, tt)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=cal.decile, y=cal.uplift_predit * 100, name=t("prédit", "predicted"),
                         marker_color=T.COULEURS_APPRENANTS[choix]))
    fig.add_trace(go.Scatter(x=cal.decile, y=cal.uplift_observe * 100, name=t("observé", "observed"), mode="markers+lines",
                             marker=dict(size=11, color=T.ROUGE, symbol="x-thin", line=dict(width=3, color=T.ROUGE)),
                             line=dict(color=T.ROUGE, width=1.5, dash="dot")))
    fig.add_hline(y=0, line=dict(color=T.TEXTE, width=1))
    fig.update_layout(height=430, title=t(f"Prédit ou observé, décile par décile ({choix})",
                                          f"Predicted vs observed, decile by decile ({choix})"),
                      xaxis=dict(title=t("Décile de score (1 = jugés les plus réceptifs)", "Score decile (1 = judged most responsive)"),
                                 dtick=1),
                      yaxis_title=t("Uplift sur la visite (points de %)", "Uplift on visits (pp)"))
    T.graphique(fig)
    T.note(t("Chaque décile ne compte qu'environ 1 300 clients : les croix rouges (observé) sont bruitées, c'est normal.",
             "Each decile holds only about 1,300 customers: the red crosses (observed) are noisy, as expected."))
with st.expander(t("Définitions : courbe de Qini et valeur d'une politique", "Definitions: Qini curve and policy value")):
    st.latex(r"Q(k)=Y_T(k)-Y_C(k)\,\frac{N_T(k)}{N_C(k)}")
    st.markdown(t("Parmi les k clients les mieux classés : Y<sub>T</sub>, Y<sub>C</sub> visites cumulées chez ceux qui ont "
                  "reçu l'e-mail et chez les autres, N<sub>T</sub>, N<sub>C</sub> leurs effectifs. Le coefficient de Qini est "
                  "l'aire entre cette courbe et la diagonale du ciblage au hasard.",
                  "Among the k best-ranked customers: Y<sub>T</sub>, Y<sub>C</sub> cumulative visits among those who got the "
                  "e-mail and the others, N<sub>T</sub>, N<sub>C</sub> their counts. The Qini coefficient is the area "
                  "between this curve and the random-targeting diagonal."), unsafe_allow_html=True)
    st.latex(r"V(\pi)=0{,}60\cdot\frac1n\sum_i\Big[\pi_i\frac{T_iY_i}{e}+(1-\pi_i)\frac{(1-T_i)Y_i}{1-e}\Big]-0{,}02\cdot\bar\pi"
             if T.LANGUE == "fr" else
             r"V(\pi)=0.60\cdot\frac1n\sum_i\Big[\pi_i\frac{T_iY_i}{e}+(1-\pi_i)\frac{(1-T_i)Y_i}{1-e}\Big]-0.02\cdot\bar\pi")
    st.markdown(t("Valeur d'une politique d'envoi π, estimée sur l'échantillon test tiré au sort (e = part des clients ayant "
                  "reçu l'e-mail).", "Value of a sending policy π, estimated on the randomised test sample (e = share of "
                                     "customers who received the e-mail)."))

T.pied()
