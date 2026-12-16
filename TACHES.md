# Répartition des tâches

Trois personnes sur la partie A (la plus longue), deux sur la B. Remplacer « … » par vos prénoms.
Chaque membre a une issue GitHub qui reprend sa liste : cocher au fur et à mesure.

| Membre | Partie | Étapes | Notebook | Fonctions (`projet_causal.py`) | Questions | Tests (`-k`) |
|---|---|---|---|---|---|---|
| 1 — … | A | 0, 1, 2 | `A1_reference_et_piege` | `difference_moyennes`, `smd` | Q1, Q2 | `moyennes or smd` |
| 2 — … | A | 3, 4 | `A2_dag_et_propension` | `score_propension`, `restreindre_support` | Q3, Q4 | `propension or support` |
| 3 — … | A | 5, 6 | `A3_att_et_placebo` | `att_regression`, `att_ipw`, `att_appariement`, `att_aipw`, `bootstrap` | Q5, Q6 | `att or bootstrap` |
| 4 — … | B | 7, 8 | `B1_abtest_et_learners` | `test_srm`, `cuped`, `s_learner`, `t_learner`, `x_learner`, `dr_learner` | Q7, Q8 | `srm or cuped or learner` |
| 5 — … | B | 9 + synthèse | `B2_qini_et_decision` | `courbe_qini`, `coefficient_qini`, `uplift_par_decile`, `valeur_politique` | Q9 | `qini or decile or politique` |

Rôles transverses :

- **Intégrateur** (membre 1, qui finit le plus tôt) : fusionne les Pull Requests, lance `python outils/assembler_notebook.py`, puis « Restart & Run All » sur le notebook final.
- **Note de synthèse + diapos** : membre 5, avec un paragraphe fourni par chacun (ses chiffres clés et une limite).
- **Relecture des Q** : 1 relit 2, 2 relit 3, 3 relit 4, 4 relit 5, 5 relit 1.

## Dépendances (qui attend qui)

- **Membre 3 dépend du membre 2** (`score_propension`, `restreindre_support`, utilisés par `pipeline_att` et `bootstrap`). → Le membre 2 livre ces deux fonctions **en premier**, dans la première heure. En attendant, le membre 3 code ses estimateurs : ses tests utilisent le vrai score simulé, il n'a pas besoin du membre 2 pour les faire passer (sauf `bootstrap`).
- **Membre 5 dépend du membre 4** (uplifts prédits, sauvegardés dans `donnees/uplifts_test.csv` à la fin de B1). → En attendant, le membre 5 code et teste ses fonctions sur données simulées.
- **Membres 1, 3 et 4** utilisent `difference_moyennes` (membre 1) pour la référence, le naïf, le placebo et l'A/B test. → Le membre 1 la livre dans les 30 premières minutes.

## Membre 1 — Référence expérimentale et piège observationnel

- [x] Installer l'environnement, vérifier que `cp.charger_lalonde()` et `cp.charger_hillstrom()` marchent, aider les autres si besoin
- [x] `difference_moyennes` (différence de moyennes + IC 95 % de Welch) → **livrer vite**
- [x] `smd` (avec option `poids`)
- [x] Étape 1 : effet dans l'essai, régression ajustée, tableau des SMD dans l'essai
- [x] Étape 2 : comparaison naïve NSW vs CPS, tableau moyennes + SMD, histogrammes re75 / re78
- [x] Q1 et Q2 rédigées (décomposition naïf = ATT + biais, biais chiffré)
- [x] Ensuite : intégrateur (fusion des PR, notebook final)

## Membre 2 — DAG, score de propension, recouvrement

- [x] `score_propension` (logit et gradient boosting) → **livrer en premier**
- [x] `restreindre_support` → **livrer en premier**
- [x] Étape 3 : critique du DAG, chemins backdoor, ensemble d'ajustement
- [x] Étape 4 : histogrammes du logit du score (deux modèles), support commun, poids ATT, taille effective, love plot avant / après
- [x] Q3 et Q4 rédigées
- [x] Ensuite : aider le membre 3 (forest plot ou placebo)

## Membre 3 — Estimer l'ATT, test placebo

- [x] `att_regression` (g-computation)
- [x] `att_ipw` (poids e/(1−e) normalisés)
- [x] `att_appariement` (plus proche voisin sur le logit du score, avec remise)
- [x] `att_aipw` (doublement robuste)
- [x] `bootstrap` (IC percentile, score ré-estimé à chaque réplique)
- [x] Étape 5 : tableau des 4 estimateurs + IC, forest plot avec naïf, MCO simple et référence
- [x] Étape 6 : test placebo sur re75 (IPW et AIPW + IC), comparaison avec l'essai
- [x] Q5 et Q6 rédigées (dont la conclusion en 5 lignes pour un décideur public)

## Membre 4 — A/B test et méta-apprenants

- [x] `test_srm` (khi-deux sur les effectifs des 3 bras)
- [x] `cuped`
- [x] Étape 7 : SRM, tableau des effets (hommes vs aucun, femmes vs aucun) sur visit, conversion, spend ; CUPED sur visit et spend
- [x] `s_learner`, `t_learner`, `x_learner`, `dr_learner`
- [x] Étape 8 : uplifts sur l'échantillon test, uplift moyen selon `womens`, corrélations entre apprenants
- [x] Sauvegarder `donnees/uplifts_test.csv` pour le membre 5 → **livrer dès que les learners marchent**
- [x] Q7 et Q8 rédigées

## Membre 5 — Qini, décision, synthèse

- [x] `courbe_qini`, `coefficient_qini`
- [x] `uplift_par_decile`
- [x] `valeur_politique`
- [x] Étape 9 : courbes de Qini (4 apprenants, règle métier, diagonale), calibration par décile, tableau des politiques (part ciblée, valeur par client, gain pour 100 000 clients)
- [x] Q9 rédigée
- [x] Note de synthèse d'une page (`rapport/note_synthese.md` → PDF)
- [x] 3 diapos pour l'oral (`rapport/plan_oral.md`)

## Planning indicatif (8 h)

| Créneau | Tout le monde |
|---|---|
| 0:00 – 0:15 | Clone, installation, chargement des données, création des branches |
| 0:15 – 1:00 | Membre 1 livre `difference_moyennes` ; membre 2 livre le score et le support |
| 1:00 – 5:00 | Chacun avance sur ses étapes ; point de 5 min toutes les heures |
| 5:00 – 6:00 | Toutes les PR fusionnées ; Q relues en croisé |
| 6:00 – 7:00 | Notebook final assemblé et relancé de bout en bout ; note de synthèse |
| 7:00 – 8:00 | Diapos, répétition de l'oral, dépôt |

## Questions à poser au prof

- [x] Fournit-il son propre `projet_causal.py` / `test_projet.py` ? (si oui, on recopie nos fonctions dedans)
- [x] L'oral est « par binôme » : comment l'organiser à 5 ?
- [x] Un seul dépôt pour le groupe, sur quelle plateforme ?
