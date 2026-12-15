import streamlit as st

import dessins as S
import theme as T

T.titre_page("Comprendre",
             "Les fiches de révision",
             "Chaque méthode du projet sur une fiche bristol : l'idée en deux phrases, la formule quand elle aide. "
             "Tout est codé à la main dans projet_causal.py.")

st.markdown("## Le problème de départ")
S.illus_deux_mondes()
g, d = st.columns(2, gap="large")
with g:
    st.latex(r"\tau_i = Y_i(1) - Y_i(0)")
    st.markdown("L'effet pour une personne est l'écart entre ses deux destins possibles. On n'en observe jamais qu'un : "
                "c'est le problème fondamental de l'inférence causale.")
with d:
    st.latex(r"\text{ATT}=E[\,Y(1)-Y(0)\mid T=1\,]")
    st.latex(r"\tau(x)=E[\,Y(1)-Y(0)\mid X=x\,]")
    st.markdown("On estime donc des moyennes : l'**ATT**, l'effet sur ceux qui ont été traités (partie A), et l'**uplift** "
                "τ(x), l'effet pour un profil donné (partie B).")

st.markdown("## Partie A : mesurer l'effet d'un programme")
fiches_a = [
    ("Tirage au sort", "Traités et témoins deviennent comparables en moyenne, même sur l'invisible. Une différence de "
                       "moyennes donne alors l'effet."),
    ("Ignorabilité", "Sans tirage au sort, on suppose qu'à caractéristiques égales, le traitement est « comme tiré au "
                     "sort ». Cela ne se teste pas : on l'argumente avec un graphe causal."),
    ("Score de propension", "La probabilité d'être traité, sachant ses caractéristiques. Il se juge à l'équilibre qu'il "
                            "crée (écart standardisé sous 0,1), pas à sa précision."),
    ("Support commun", "On ne garde que les témoins qui ont un « jumeau » parmi les traités. Sans jumeau, un estimateur "
                       "invente."),
    ("g-computation", "Apprendre le revenu des témoins, prédire ce que les traités auraient gagné sans programme, "
                      "faire la moyenne de l'écart."),
    ("IPW", "Repondérer les témoins par e/(1−e) pour qu'ils ressemblent aux traités."),
    ("Appariement", "Associer chaque traité au témoin au score le plus proche, puis moyenner les écarts."),
    ("AIPW", "Combine modèle du revenu et score. Reste juste si l'un des deux est bon : on dit doublement robuste."),
    ("Test placebo", "Appliquer la méthode à un résultat que le programme ne peut pas changer. Un effet non nul trahit "
                     "un biais restant."),
]
for i in range(0, len(fiches_a), 3):
    cols = st.columns(3, gap="medium")
    for col, (t, x) in zip(cols, fiches_a[i:i + 3]):
        with col:
            T.fiche(t, x)
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
with st.expander("La formule de l'AIPW pour l'ATT"):
    st.latex(r"\hat\tau=\frac1{n_1}\sum_i\Big[T_i\big(Y_i-\hat m_0(X_i)\big)-(1-T_i)\,\frac{\hat e(X_i)}{1-\hat e(X_i)}"
             r"\big(Y_i-\hat m_0(X_i)\big)\Big]")

st.markdown("## Partie B : cibler grâce à l'uplift")
fiches_b = [
    ("SRM", "Vérifier que chaque bras a la taille prévue. Un écart signale un bug dans le tirage au sort."),
    ("CUPED", "Retirer du résultat la part expliquée par une donnée d'avant le test. Moins de bruit, pas de biais."),
    ("S-learner", "Un seul modèle, le traitement en variable. Simple, mais il peut « oublier » le traitement."),
    ("T-learner", "Un modèle par groupe, puis la différence des deux prédictions."),
    ("X-learner", "Impute l'effet de chaque client dans chaque groupe, puis apprend cet effet. Bon quand les groupes "
                  "sont déséquilibrés."),
    ("DR-learner", "Apprend un pseudo-résultat doublement robuste, calculé hors échantillon pour ne pas sur-apprendre."),
    ("Courbe de Qini", "Visites gagnées en ciblant d'abord les clients les mieux classés, mesurées sur le test tiré au sort."),
    ("Calibration", "Comparer, décile par décile, l'uplift prédit et l'uplift observé."),
    ("Décision", "Envoyer si l'uplift prédit fois 0,60 $ dépasse 0,02 $. La valeur d'une politique se mesure sur le test."),
]
for i in range(0, len(fiches_b), 3):
    cols = st.columns(3, gap="medium")
    for col, (t, x) in zip(cols, fiches_b[i:i + 3]):
        with col:
            T.fiche(t, x)
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
with st.expander("La formule de la courbe de Qini"):
    st.latex(r"Q(k)=Y_T(k)-Y_C(k)\,\frac{N_T(k)}{N_C(k)}")
    st.markdown("Y<sub>T</sub>, Y<sub>C</sub> : visites cumulées chez les traités et les témoins parmi les k premiers ; "
                "N<sub>T</sub>, N<sub>C</sub> : leurs effectifs.", unsafe_allow_html=True)

st.markdown("## Qui a fait quoi")
roles = [("Membre 1", "Référence expérimentale et piège observationnel"),
         ("Membre 2", "Graphe causal, score de propension, recouvrement"),
         ("Membre 3", "Estimateurs de l'ATT, bootstrap, placebo"),
         ("Membre 4", "A/B test et méta-apprenants"),
         ("Membre 5", "Qini, calibration, décision et synthèse")]
cols = st.columns(5, gap="small")
for col, (m, r) in zip(cols, roles):
    with col:
        T.fiche(m, r)

T.pied()
