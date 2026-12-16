<div align="center">

<img src="docs/assets/banner.svg" alt="Former, puis cibler : du biais de sélection à l'uplift modeling" width="100%"/>

<br/>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![statsmodels](https://img.shields.io/badge/statsmodels-4051B5?style=flat-square)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=flat-square&logo=jupyter&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![Équipe](https://img.shields.io/badge/équipe-5%20membres-6366F1?style=flat-square)

**Mesurer un effet causal sans essai randomisé, puis transformer cet effet en décision rentable.**<br/>
Deux jeux de données publics · deux décisions réelles · des estimateurs codés à la main, sans bibliothèque causale toute faite.

[Le projet](#-le-projet) · [Application](#️-application-interactive) · [Équipe](#-équipe-et-répartition) · [Démarrage](#-démarrage-rapide) · [Structure](#-structure-du-dépôt) · [Tests](#-tests) · [Workflow](#-workflow-git) · [Livrables](#-livrables)

</div>

---

## 🎯 Le projet

<img src="docs/assets/pipeline.svg" alt="Les deux parties du projet et leurs étapes" width="100%"/>

| | **Partie A : évaluer une politique publique** | **Partie B : décider d'une action marketing** |
|---|---|---|
| **Question** | Le programme de formation NSW (1976-77) a-t-il augmenté les revenus ? | À quels clients envoyer l'e-mail promotionnel ? |
| **Données** | Essai randomisé NSW (445 personnes) + 15 992 témoins CPS | A/B test à 3 bras sur 64 000 clients (Hillstrom, 2008) |
| **Enjeu** | La comparaison naïve se trompe de signe : il faut corriger le biais de sélection | Cibler ceux que l'e-mail fait changer d'avis, pas ceux qui achètent déjà |
| **Méthodes** | DAG · score de propension · g-computation · IPW · appariement · AIPW · bootstrap · placebo | SRM · CUPED · S/T/X/DR-learner · courbe de Qini · valeur d'une politique |

> [!NOTE]
> L'essai randomisé de la partie A donne une **vérité terrain** : on peut juger si les méthodes observationnelles retrouvent le vrai effet, ce qu'on ne peut presque jamais faire dans un vrai projet.

## 🖥️ Application interactive

<p align="center">
  <a href="https://causal-uplift.streamlit.app"><img src="https://static.streamlit.io/badges/streamlit_badge_black_white.svg" alt="Ouvrir l'application en ligne"/></a>
</p>

**🌐 Démo en ligne : [causal-uplift.streamlit.app](https://causal-uplift.streamlit.app)** (français / anglais, mode clair / sombre)

<table>
  <tr>
    <td width="50%"><a href="https://causal-uplift.streamlit.app"><img src="docs/assets/app_accueil.jpg" alt="Page d'accueil : le biais de sélection en animation"/></a><br/><sub><b>Accueil</b> : le biais de sélection, en animation</sub></td>
    <td width="50%"><a href="https://causal-uplift.streamlit.app/partie_a"><img src="docs/assets/app_partie_a.jpg" alt="Partie A : effet réel, comparaison naïve et biais de sélection"/></a><br/><sub><b>Partie A</b> : effet réel, comparaison naïve, biais</sub></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://causal-uplift.streamlit.app/partie_b"><img src="docs/assets/app_partie_b.jpg" alt="Partie B : l'A/B test e-mail de Hillstrom"/></a><br/><sub><b>Partie B</b> : l'A/B test e-mail</sub></td>
    <td width="50%"><a href="https://causal-uplift.streamlit.app/ciblage"><img src="docs/assets/app_ciblage.jpg" alt="Simulateur de ciblage : à qui envoyer l'e-mail"/></a><br/><sub><b>Ciblage</b> : simulateur de politique d'envoi</sub></td>
  </tr>
</table>

Une application **Streamlit** présente tout le projet de façon visuelle et pédagogique : le piège du biais de sélection, l'A/B test, les courbes de Qini et un **simulateur de décision** où l'on règle la valeur d'une visite et le coût d'un e-mail pour voir la politique optimale changer en direct.

| Page | Contenu |
|---|---|
| **Présentation du projet** | Chiffres clés calculés en direct, les deux questions, la démarche |
| **Partie A · Le piège du biais de sélection** | Deux populations comparées, décomposition naïf = effet + biais, graphe causal, forest plot des estimateurs, test placebo |
| **Partie B · L'A/B test e-mail** | Effets moyens avec IC, hétérogénéité par profil client, uplift prédit par les 4 méta-apprenants |
| **Partie B · Qui doit recevoir l'e-mail ?** | Courbes et coefficients de Qini, calibration par décile, simulateur de politique d'envoi |

```bash
pip install -r app/requirements-app.txt
streamlit run app/app.py
```

Sous Windows avec Anaconda : double-cliquer sur `lancer_app.bat`. L'application calcule tout en direct à partir de `projet_causal.py`.

> [!NOTE]
> L'application est un complément hors du projet noté (Streamlit et Plotly ne font pas partie des bibliothèques autorisées pour le rendu).

## 👥 Équipe et répartition

<img src="docs/assets/equipe.svg" alt="Rôles des 5 membres et dépendances entre eux" width="100%"/>

| | Rôle | Fonctions à coder | Questions | Notebook |
|:-:|---|---|:-:|:-:|
| 🔵 **1** | Référence expérimentale et piège observationnel | `difference_moyennes` · `smd` | Q1 · Q2 | `A1` |
| 🟣 **2** | DAG, score de propension, recouvrement | `score_propension` · `restreindre_support` | Q3 · Q4 | `A2` |
| 🔴 **3** | Estimateurs de l'ATT, bootstrap, placebo | `att_regression` · `att_ipw` · `att_appariement` · `att_aipw` · `bootstrap` | Q5 · Q6 | `A3` |
| 🟠 **4** | A/B test et méta-apprenants | `test_srm` · `cuped` · `s_learner` · `t_learner` · `x_learner` · `dr_learner` | Q7 · Q8 | `B1` |
| 🟢 **5** | Qini, décision et synthèse | `courbe_qini` · `coefficient_qini` · `uplift_par_decile` · `valeur_politique` | Q9 | `B2` |

La checklist détaillée de chacun, les dépendances et le planning sont dans **[TACHES.md](TACHES.md)**.

## 🚀 Démarrage rapide

```bash
git clone https://github.com/mkh-dev/causal-ml-uplift-modeling.git
cd causal-ml-uplift-modeling
python -m venv .venv
.venv\Scripts\activate            # macOS / Linux : source .venv/bin/activate
pip install -r requirements.txt
```

Les données se téléchargent toutes seules au premier appel, puis restent en cache dans `donnees/` (non versionné) :

```python
import projet_causal as cp

nsw, obs = cp.charger_lalonde()    # essai NSW + échantillon observationnel (NSW traités + CPS)
hill = cp.charger_hillstrom()      # A/B test e-mail, 64 000 clients
```

<details>
<summary><b>Sources des données</b></summary>

- **LaLonde / NSW + CPS** : paquet Python [`causaldata`](https://pypi.org/project/causaldata/) ; données d'origine sur la [page de R. Dehejia](https://users.nber.org/~rdehejia/data/.nswdata2.html).
- **Hillstrom** : [`hillstorm_no_indices.csv.gz`](https://hillstorm1.s3.us-east-2.amazonaws.com/hillstorm_no_indices.csv.gz) ; présentation d'origine sur le [blog MineThatData](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html).

</details>

## 📁 Structure du dépôt

```
causal-ml-uplift-modeling/
├── projet_causal.py            # section 0 fournie, puis une section par membre (complète)
├── test_projet.py              # 23 tests sur données simulées (effet vrai connu), tous réussis
├── notebooks/
│   ├── A1_reference_et_piege.ipynb     # membre 1
│   ├── A2_dag_et_propension.ipynb      # membre 2
│   ├── A3_att_et_placebo.ipynb         # membre 3
│   ├── B1_abtest_et_learners.ipynb     # membre 4
│   ├── B2_qini_et_decision.ipynb       # membre 5
│   └── projet_final.ipynb              # LIVRABLE : les 5 notebooks assemblés et exécutés
├── outils/
│   └── assembler_notebook.py   # fusionne les 5 notebooks en un notebook final
├── rapport/
│   ├── note_synthese.pdf       # LIVRABLE : note de synthèse d'une page
│   ├── note_synthese.md        # même contenu, en Markdown
│   ├── soutenance_3_diapos.pptx # LIVRABLE : oral de 5 min, 3 diapos, notes du présentateur
│   └── plan_oral.md            # plan des 3 diapos
├── docs/assets/                # visuels du README
├── TACHES.md                   # répartition, checklists, planning
└── requirements.txt
```

## ✅ Tests

Chaque test simule des données dont l'effet causal est **connu** et vérifie que l'estimateur le retrouve. Une fonction est terminée quand ses tests passent.

```bash
python -m pytest -q test_projet.py                      # tous les tests
python -m pytest -q test_projet.py -k "att or bootstrap" # ceux d'un membre
```

| Membre | Mot-clé `-k` | Ce qui est vérifié |
|:-:|---|---|
| 1 | `moyennes or smd` | IC de Welch de la bonne largeur, SMD exactes (pondérées ou non) |
| 2 | `propension or support` | score corrélé au vrai score, support commun correct |
| 3 | `att or bootstrap` | ATT retrouvé malgré un naïf biaisé, double robustesse de l'AIPW, IC qui couvre l'effet |
| 4 | `srm or cuped or learner` | SRM détecté, réduction de variance de CUPED, uplift hétérogène retrouvé |
| 5 | `qini or decile or politique` | courbe de Qini exacte, calibration par décile, valeur des politiques |

## 🔀 Workflow git

<img src="docs/assets/workflow.svg" alt="Cycle de travail git : pull, coder, tester, commit, Pull Request, main" width="100%"/>

> [!IMPORTANT]
> - **Une branche par membre** : `membre1-reference`, `membre2-propension`, `membre3-att`, `membre4-learners`, `membre5-qini`.
> - Chacun ne modifie **que sa section** de `projet_causal.py` et son notebook. Pour toucher à la section 0, prévenir le groupe.
> - Avant de committer un notebook : *Kernel → Restart & Clear Output*, pour éviter les conflits sur les sorties.

## 📦 Livrables

| Livrable | Points |
|---|:-:|
| Réponses rédigées Q1 à Q9 (raisonnement causal, 3 à 6 lignes chacune) | **8** |
| Code correct, tous les tests passent, notebook exécuté de bout en bout | **6** |
| Note de synthèse d'une page (PDF) + oral de 5 min, 3 diapos maximum | **4** |
| Graphiques lisibles et commentés | **2** |

**État : projet terminé.** Les trois livrables demandés sont dans le dépôt :

1. [`notebooks/projet_final.ipynb`](notebooks/projet_final.ipynb), exécuté de bout en bout (≈ 1 min), avec `projet_causal.py` complet (23 tests sur 23 réussis) ;
2. [`rapport/note_synthese.pdf`](rapport/note_synthese.pdf), une page : questions, méthodes, chiffres clés avec IC, limites, deux recommandations ;
3. [`rapport/soutenance_3_diapos.pptx`](rapport/soutenance_3_diapos.pptx), 3 diapositives avec le texte de l'oral dans les notes.

Pour régénérer le notebook final : `python outils/assembler_notebook.py`, puis `jupyter nbconvert --to notebook --execute --inplace notebooks/projet_final.ipynb` (ou « Restart & Run All »).

> [!WARNING]
> Bibliothèques autorisées : numpy, pandas, scikit-learn, statsmodels, scipy, matplotlib. **Aucune bibliothèque causale toute faite** (DoWhy, EconML, CausalML, CausalInference…).

## 📚 Références

- R. LaLonde, *Evaluating the econometric evaluations of training programs with experimental data*, American Economic Review, 1986.
- R. Dehejia et S. Wahba, *Causal effects in nonexperimental studies*, JASA, 1999.
- S. Künzel et al., *Metalearners for estimating heterogeneous treatment effects using machine learning*, PNAS, 2019.
- E. Kennedy, *Towards optimal doubly robust estimation of heterogeneous causal effects*, Electronic Journal of Statistics, 2023.
- N. Radcliffe, *Using control groups to target on predicted lift*, Direct Marketing Analytics Journal, 2007.
- A. Deng et al., *Improving the sensitivity of online controlled experiments by utilizing pre-experiment data* (CUPED), WSDM, 2013.
- S. Cunningham, [*Causal Inference: The Mixtape*](https://mixtape.scunning.com/), Yale University Press, 2021.
