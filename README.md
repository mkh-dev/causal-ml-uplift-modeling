# Projet Machine Learning causal — Former, puis cibler

Du biais de sélection à l'uplift : deux jeux de données publics, deux décisions réelles.

| | Partie A — LaLonde / NSW | Partie B — Hillstrom |
|---|---|---|
| Question | Le programme de formation NSW a-t-il augmenté les revenus ? | À qui envoyer l'e-mail promotionnel ? |
| Données | Essai randomisé NSW (445 personnes) + 15 992 témoins CPS | A/B test e-mail à 3 bras, 64 000 clients |
| Durée | ≈ 4 h 10 | ≈ 2 h 40 (+ 1 h 10 de synthèse) |

**La répartition des tâches est dans [TACHES.md](TACHES.md).**

## Installation

```bash
git clone <url-du-depot>
cd projet-ml-causal
python -m venv .venv
# Windows : .venv\Scripts\activate      macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
```

Les données se téléchargent toutes seules au premier appel, puis sont gardées dans `donnees/` (non versionné) :

```python
import projet_causal as cp
nsw, obs = cp.charger_lalonde()   # paquet causaldata
hill = cp.charger_hillstrom()     # fichier hillstorm_no_indices.csv.gz
```

Sources : [causaldata](https://pypi.org/project/causaldata/) (données d'origine sur la [page de R. Dehejia](https://users.nber.org/~rdehejia/data/.nswdata2.html)) ; [Hillstrom](https://hillstorm1.s3.us-east-2.amazonaws.com/hillstorm_no_indices.csv.gz) ([blog MineThatData](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html)).

## Organisation du dépôt

```
projet_causal.py        fonctions : section 0 fournie, puis une section par membre (TODO)
test_projet.py          tests sur données simulées (effet vrai connu)
notebooks/              un notebook par membre (A1, A2, A3, B1, B2)
outils/                 assembler_notebook.py : fusionne les 5 notebooks en un seul
rapport/                note de synthèse (1 page) et plan des 3 diapos
donnees/                créé au chargement, ignoré par git
```

## Tester son travail

```bash
python -m pytest -q test_projet.py -k smd          # un groupe de tests
python -m pytest -q test_projet.py                 # tout
```

Mots-clés : membre 1 `moyennes or smd` · membre 2 `propension or support` · membre 3 `att or bootstrap` · membre 4 `srm or cuped or learner` · membre 5 `qini or decile or politique`.

Une fonction est « finie » quand ses tests passent. Si le prof fournit son propre `test_projet.py`, on le met à la place de celui-ci.

## Règles git (à lire avant de coder)

1. **Une branche par membre** : `git checkout -b membre1-reference` (idem `membre2-propension`, `membre3-att`, `membre4-learners`, `membre5-qini`).
2. **Chacun ne modifie que** sa section de `projet_causal.py` et son notebook. Toucher à la section 0 ou au notebook d'un autre : prévenir le groupe d'abord.
3. **Avant de commencer chaque session** : `git pull origin main`, puis `git merge main` dans sa branche.
4. **Commits petits et fréquents**, message clair : `git commit -m "membre 3 : att_ipw + test"`.
5. **Livrer = Pull Request vers `main`**, seulement quand ses tests passent. Un autre membre relit et fusionne.
6. **Notebooks** : faire « Kernel → Restart & Clear Output » avant de committer (évite les conflits sur les sorties).

## Livrables et barème

- Notebook exécuté de bout en bout + `projet_causal.py` complété (tous les tests passent) — **6 pts**
- Réponses rédigées Q1 à Q9 (3 à 6 lignes chacune) — **8 pts**
- Graphiques lisibles et commentés — **2 pts**
- Note de synthèse d'une page (PDF) + oral de 5 min, 3 diapos max — **4 pts**

Bibliothèques autorisées : numpy, pandas, scikit-learn, statsmodels, scipy, matplotlib. **Pas de bibliothèque causale toute faite** (DoWhy, EconML, CausalML, CausalInference…).
