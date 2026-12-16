"""Assemble les 5 notebooks des membres en un seul notebook final (livrable).

Usage (depuis la racine du dépôt) :
    python outils/assembler_notebook.py
puis ouvrir notebooks/projet_final.ipynb et faire « Restart & Run All »
(ou : jupyter nbconvert --to notebook --execute --inplace notebooks/projet_final.ipynb).
"""
import json
import uuid
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent.parent / "notebooks"
ORDRE = ["A1_reference_et_piege.ipynb", "A2_dag_et_propension.ipynb", "A3_att_et_placebo.ipynb",
         "B1_abtest_et_learners.ipynb", "B2_qini_et_decision.ipynb"]

INTRO = """# Projet Machine Learning causal — Former, puis cibler

Notebook final, assemblé à partir des notebooks des cinq membres (`python outils/assembler_notebook.py`) puis exécuté de bout en bout.

| | Partie A — LaLonde / NSW | Partie B — Hillstrom |
|---|---|---|
| Question | Le programme NSW a-t-il augmenté les revenus de ses bénéficiaires ? | À qui envoyer l'e-mail promotionnel ? |
| Étapes | 0 à 6 (membres 1, 2, 3) | 7 à 9 (membres 4, 5) |

Les estimateurs sont codés dans `projet_causal.py` (tous les tests de `test_projet.py` passent). Les réponses Q1 à Q9 suivent chaque étape."""

SYNTHESE = """## 4. Synthèse

**Partie A.** L'essai randomisé donne un effet du programme NSW de **+1 794 $** sur les revenus de 1978 (IC 95 % [474 ; 3 115]). Sans tirage au sort, la comparaison naïve avec la CPS conclut à une perte de **−8 498 $** : le biais de sélection (≈ −10 300 $) inverse le signe. Après score de propension, support commun et pondération ATT, les quatre estimateurs retrouvent **+1 388 à +1 604 $**, avec des IC larges (taille effective ≈ 106 témoins). Le test placebo sur re75 échoue quand on n'ajuste que sur 1974 : l'ajustement doit inclure re75, et l'ignorabilité reste une hypothèse.

**Partie B.** L'A/B test est sain (SRM p = 0,90). L'e-mail Femmes augmente la visite de **+4,5 points** [3,9 ; 5,2] ; l'effet est concentré chez les clientes ayant déjà acheté des articles femmes (≈ +7 points contre +1 à 2). Sur l'échantillon test, le S-learner classe le mieux (Qini 51,2) mais la règle métier fait presque aussi bien (50,0). La règle métier est la politique la plus rentable : **7 751 $ pour 100 000 clients**, soit **+549 $** [145 ; 965] par rapport à l'envoi à tous.

**Recommandations.** (1) Évaluer les programmes sociaux par tirage au sort ; à défaut, ajuster au minimum sur les revenus des deux années précédentes et publier des tests de robustesse. (2) Cibler l'e-mail Femmes sur les acheteuses d'articles femmes, puis valider cette politique par un nouvel A/B test (politique ciblée contre envoi à tous) avant de la généraliser.

Livrables associés : `rapport/note_synthese.pdf` (note d'une page) et `rapport/soutenance_3_diapos.pptx` (oral de 5 minutes)."""


def _texte(cellule):
    src = cellule.get("source", "")
    return "".join(src) if isinstance(src, list) else src


def _md(texte):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {}, "source": texte}


def main():
    cellules = [_md(INTRO)]
    metadata = {}
    lignes_setup = set()
    for i, nom in enumerate(ORDRE):
        nb = json.loads((DOSSIER / nom).read_text(encoding="utf-8"))
        metadata = metadata or nb.get("metadata", {})
        for c in nb["cells"]:
            texte = _texte(c)
            if c["cell_type"] == "code":
                if texte.startswith("nsw, obs = cp.charger_lalonde") and i > 0:
                    continue  # données déjà chargées par le premier notebook
                if "import projet_causal as cp" in texte:
                    if i == 0:
                        lignes_setup = {l.strip() for l in texte.splitlines() if l.strip()}
                    else:
                        # on ne garde que les lignes propres à ce notebook (ex. couleurs, dossier des figures)
                        reste = [l for l in texte.splitlines() if l.strip() and l.strip() not in lignes_setup
                                 and not l.startswith(("%matplotlib", "import sys"))]
                        if not reste:
                            continue
                        texte = "\n".join(reste)
                c = {"cell_type": "code", "id": uuid.uuid4().hex[:8], "metadata": {},
                     "source": texte, "outputs": [], "execution_count": None}
            else:
                c = {"cell_type": c["cell_type"], "id": uuid.uuid4().hex[:8],
                     "metadata": c.get("metadata", {}), "source": texte}
            cellules.append(c)
    cellules.append(_md(SYNTHESE))
    sortie = DOSSIER / "projet_final.ipynb"
    sortie.write_text(json.dumps({"cells": cellules, "metadata": metadata, "nbformat": 4, "nbformat_minor": 5},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    print("Écrit :", sortie, "-", len(cellules), "cellules")


if __name__ == "__main__":
    main()
