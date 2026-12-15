"""Assemble les 5 notebooks des membres en un seul notebook final (livrable).

Usage (depuis la racine du dépôt) :
    python outils/assembler_notebook.py
puis ouvrir notebooks/projet_final.ipynb et faire « Restart & Run All ».
"""
import json
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent.parent / "notebooks"
ORDRE = ["A1_reference_et_piege.ipynb", "A2_dag_et_propension.ipynb", "A3_att_et_placebo.ipynb",
         "B1_abtest_et_learners.ipynb", "B2_qini_et_decision.ipynb"]


def _texte(cellule):
    src = cellule.get("source", "")
    return "".join(src) if isinstance(src, list) else src


def main():
    cellules = [{"cell_type": "markdown", "metadata": {},
                 "source": "# Projet Machine Learning causal — Former, puis cibler\n\nNotebook final assemblé."}]
    metadata = {}
    for i, nom in enumerate(ORDRE):
        nb = json.loads((DOSSIER / nom).read_text(encoding="utf-8"))
        metadata = metadata or nb.get("metadata", {})
        for c in nb["cells"]:
            texte = _texte(c)
            # le chargement des données et le setup ne sont gardés qu'une fois
            if i > 0 and c["cell_type"] == "code" and (
                    "import projet_causal as cp" in texte or texte.startswith(("nsw, obs = cp.charger_lalonde",))):
                continue
            if c["cell_type"] == "code":
                c["outputs"], c["execution_count"] = [], None
            cellules.append(c)
    sortie = DOSSIER / "projet_final.ipynb"
    sortie.write_text(json.dumps({"cells": cellules, "metadata": metadata, "nbformat": 4, "nbformat_minor": 5},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    print("Écrit :", sortie, "-", len(cellules), "cellules")


if __name__ == "__main__":
    main()
