import streamlit as st

import theme as T

T.entete("Comprendre",
         "Les méthodes, expliquées simplement",
         "Chaque méthode du projet en quelques lignes : l'idée, la formule, et quand elle marche. "
         "Tout est codé à la main dans projet_causal.py, sans bibliothèque causale toute faite.")

onglets = st.tabs(["Les bases", "Partie A · effet d'un programme", "Partie B · uplift et ciblage", "L'équipe et le code"])

with onglets[0]:
    g, d = st.columns(2, gap="large")
    with g:
        st.markdown("#### Résultats potentiels")
        st.markdown("Chaque individu a deux résultats possibles : **Y(1)** s'il est traité, **Y(0)** s'il ne l'est pas. "
                    "On n'en observe jamais qu'un seul : c'est le *problème fondamental de l'inférence causale*.")
        st.latex(r"\tau_i = Y_i(1) - Y_i(0) \quad\text{(jamais observé)}")
        st.markdown("#### ATE, ATT, CATE")
        st.latex(r"\text{ATE}=E[Y(1)-Y(0)] \qquad \text{ATT}=E[Y(1)-Y(0)\mid T=1] \qquad \tau(x)=E[Y(1)-Y(0)\mid X=x]")
        st.markdown("L'**ATT** est l'effet sur ceux qui ont été traités (partie A). Le **CATE** τ(x), ou *uplift*, est "
                    "l'effet pour un profil donné (partie B).")
    with d:
        st.markdown("#### Pourquoi le tirage au sort règle tout")
        st.markdown("Quand le traitement est tiré au sort, traités et témoins sont comparables en moyenne, sur tout ce "
                    "qu'on observe et tout ce qu'on n'observe pas. Une simple différence de moyennes donne alors l'effet causal.")
        st.markdown("#### Sans tirage au sort : l'ignorabilité")
        st.latex(r"\big(Y(0),Y(1)\big)\perp T \mid X")
        T.encadre("À caractéristiques X égales, le traitement est « comme tiré au sort ». Cette hypothèse ne se teste "
                  "pas directement : on la rend crédible avec un graphe causal, et on la met à l'épreuve avec un test placebo.",
                  "warn")

with onglets[1]:
    a, b = st.columns(2, gap="large")
    with a:
        with st.expander("Score de propension et support commun", expanded=True):
            st.latex(r"e(x)=P(T=1\mid X=x)")
            st.markdown("Résume toutes les covariables en une probabilité d'être traité. On ne garde que les témoins dont "
                        "le score tombe dans l'étendue de celui des traités : sans « jumeau » comparable, un estimateur "
                        "ne fait qu'extrapoler. Un bon score se juge à l'**équilibre** qu'il produit (|SMD| < 0,1), pas à son AUC.")
        with st.expander("g-computation (régression)", expanded=True):
            st.markdown("On apprend E[Y | X, T=0] sur les témoins, on prédit ce que les traités auraient gagné sans programme, "
                        "et on fait la moyenne de l'écart.")
            st.latex(r"\hat\tau=\frac1{n_1}\sum_{T_i=1}\big(Y_i-\hat m_0(X_i)\big)")
        with st.expander("IPW (pondération)"):
            st.markdown("Chaque témoin est pondéré par e/(1−e) pour ressembler aux traités : les témoins qui « auraient pu » "
                        "être traités comptent davantage.")
    with b:
        with st.expander("Appariement", expanded=True):
            st.markdown("Chaque traité est associé au témoin dont le score de propension (en logit) est le plus proche, "
                        "avec remise. L'effet est la moyenne des écarts entre paires.")
        with st.expander("AIPW : doublement robuste", expanded=True):
            st.latex(r"\hat\tau=\frac1{n_1}\sum_i\Big[T_i\big(Y_i-\hat m_0(X_i)\big)-(1-T_i)\frac{\hat e(X_i)}{1-\hat e(X_i)}"
                     r"\big(Y_i-\hat m_0(X_i)\big)\Big]")
            st.markdown("Combine le modèle du résultat et le score : il reste correct si **l'un des deux** est bien spécifié.")
        with st.expander("Bootstrap et test placebo"):
            st.markdown("**Bootstrap** : on rééchantillonne les données et on refait toute la chaîne, score compris, pour "
                        "obtenir un intervalle de confiance honnête.  \n**Placebo** : on applique la méthode au revenu de 1975, "
                        "que le programme ne peut pas avoir changé. Un « effet » non nul trahit un biais résiduel.")

with onglets[2]:
    a, b = st.columns(2, gap="large")
    with a:
        with st.expander("Lire un A/B test : SRM et CUPED", expanded=True):
            st.markdown("**SRM** : vérifier que chaque bras a bien la taille prévue (khi-deux). Un écart signale un bug de "
                        "randomisation.  \n**CUPED** : retirer de Y la part expliquée par une variable mesurée avant le test, "
                        "pour réduire la variance sans biaiser l'effet.")
            st.latex(r"Y^{cv}=Y-\theta\,(X-\bar X),\qquad \theta=\frac{\mathrm{Cov}(Y,X)}{\mathrm{Var}(X)}")
        with st.expander("Les quatre méta-apprenants", expanded=True):
            st.markdown("- **S-learner** : un seul modèle μ(x, t) ; τ(x) = μ(x,1) − μ(x,0). Simple, mais peut « gommer » "
                        "le traitement s'il pèse peu dans le modèle.\n"
                        "- **T-learner** : un modèle par groupe ; τ(x) = μ₁(x) − μ₀(x).\n"
                        "- **X-learner** : impute l'effet individuel dans chaque groupe, le régresse sur x, puis combine.\n"
                        "- **DR-learner** : régresse un pseudo-résultat doublement robuste, calculé hors échantillon "
                        "pour éviter le sur-apprentissage.")
    with b:
        with st.expander("Courbe et coefficient de Qini", expanded=True):
            st.markdown("On trie les clients du plus au moins réceptif selon le modèle, puis on compte les visites "
                        "supplémentaires obtenues en ciblant les k premiers, sur l'échantillon test randomisé.")
            st.latex(r"Q(k)=Y_T(k)-Y_C(k)\,\frac{N_T(k)}{N_C(k)}")
            st.markdown("Le **coefficient de Qini** est l'aire entre cette courbe et la diagonale du ciblage au hasard.")
        with st.expander("De l'uplift à la décision", expanded=True):
            st.latex(r"\text{envoyer si}\quad \hat\tau(x)\times 0{,}60\ \$ > 0{,}02\ \$")
            st.markdown("La valeur d'une politique se mesure sur l'échantillon test : on ne garde que les clients dont le "
                        "bras tiré au sort coïncide avec la décision, repondérés par la probabilité d'envoi.")

with onglets[3]:
    st.markdown("#### Qui a fait quoi")
    roles = [("1", "Référence expérimentale et piège observationnel", "difference_moyennes, smd", T.BLEU),
             ("2", "Graphe causal, score de propension, recouvrement", "score_propension, restreindre_support", T.VIOLET),
             ("3", "Estimateurs de l'ATT, bootstrap, placebo", "att_regression, att_ipw, att_appariement, att_aipw", T.ROSE),
             ("4", "A/B test et méta-apprenants", "test_srm, cuped, s/t/x/dr_learner", T.ORANGE),
             ("5", "Qini, calibration, décision et synthèse", "courbe_qini, uplift_par_decile, valeur_politique", T.VERT)]
    cols = st.columns(5)
    for c, (n, r, f, coul) in zip(cols, roles):
        with c:
            T.carte(f"Membre {n}", r, f, coul)
    st.markdown("<br>", unsafe_allow_html=True)
    T.encadre("Le code, les tests sur données simulées et les notebooks sont sur "
              "<a href='https://github.com/mkh-dev/causal-ml-uplift-modeling' target='_blank'>GitHub</a>. "
              "Cette application lit directement les fonctions de <code>projet_causal.py</code> : chaque section "
              "s'active d'elle-même dès que la fonction correspondante est codée.")

T.pied()
