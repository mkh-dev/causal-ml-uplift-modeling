"""Chargement des données (mis en cache) et détection des fonctions déjà codées par le groupe."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from scipy import stats

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))
import projet_causal as cp  # noqa: E402

FICHIER_UPLIFTS = RACINE / "donnees" / "uplifts_test.csv"
APPRENANTS = ["S-learner", "T-learner", "X-learner", "DR-learner"]


# ----------------------------------------------------------------------------- données

@st.cache_data(show_spinner="Chargement des données LaLonde / NSW…")
def lalonde() -> tuple[pd.DataFrame, pd.DataFrame]:
    return cp.charger_lalonde()


@st.cache_data(show_spinner="Chargement de l'A/B test Hillstrom…")
def hillstrom() -> pd.DataFrame:
    return cp.charger_hillstrom()


@st.cache_data(show_spinner="Estimation des uplifts sur l'échantillon test…")
def uplifts_test() -> pd.DataFrame | None:
    """Uplifts prédits sur l'échantillon test (fichier écrit par le notebook B1).

    Si le fichier n'existe pas (par exemple sur Streamlit Cloud, où `donnees/` n'est pas versionné),
    on refait le calcul du notebook B1 avec les méta-apprenants de `projet_causal.py`."""
    if FICHIER_UPLIFTS.exists():
        return pd.read_csv(FICHIER_UPLIFTS)
    try:
        Xa, Xt, ta, tt, ya, yt = cp.preparer_uplift(hillstrom(), bras="femmes", resultat="visit")
        learners = {"S-learner": cp.s_learner, "T-learner": cp.t_learner,
                    "X-learner": cp.x_learner, "DR-learner": cp.dr_learner}
        up = pd.DataFrame({nom: f(Xa, ta, ya, Xt) for nom, f in learners.items()})
    except NotImplementedError:
        return None
    up = up.assign(t=np.asarray(tt), y=np.asarray(yt), womens=Xt.womens.values, history=Xt.history.values)
    try:
        FICHIER_UPLIFTS.parent.mkdir(exist_ok=True)
        up.to_csv(FICHIER_UPLIFTS, index=False)
    except OSError:
        pass
    return up


# ----------------------------------------------------------------------------- statistiques d'affichage

def ecart_welch(y1, y0) -> dict:
    """Différence de moyennes et IC 95 % de Welch (affichage uniquement)."""
    y1, y0 = np.asarray(y1, float), np.asarray(y0, float)
    v1, v0 = y1.var(ddof=1) / len(y1), y0.var(ddof=1) / len(y0)
    se = np.sqrt(v1 + v0)
    ddl = (v1 + v0) ** 2 / (v1 ** 2 / (len(y1) - 1) + v0 ** 2 / (len(y0) - 1))
    q = stats.t.ppf(0.975, ddl)
    d = y1.mean() - y0.mean()
    return {"effet": d, "bas": d - q * se, "haut": d + q * se, "n1": len(y1), "n0": len(y0)}


# ----------------------------------------------------------------------------- fonctions du groupe disponibles ?

def _essai(fonction, *args, **kwargs) -> bool:
    try:
        fonction(*args, **kwargs)
        return True
    except NotImplementedError:
        return False
    except Exception:  # codée mais en erreur : on la considère disponible, l'erreur s'affichera plus tard
        return True


@st.cache_data(show_spinner=False)
def fonctions_disponibles() -> dict[str, bool]:
    rng = np.random.default_rng(0)
    n = 200
    X = pd.DataFrame(rng.normal(size=(n, 2)), columns=["a", "b"])
    t = np.r_[np.ones(n // 2), np.zeros(n // 2)].astype(int)
    y = rng.normal(size=n)
    ps = np.full(n, 0.5)
    df = X.assign(treat=t, y=y)
    return {
        "difference_moyennes": _essai(cp.difference_moyennes, df, y="y"),
        "smd": _essai(cp.smd, df, ["a"]),
        "score_propension": _essai(cp.score_propension, X, t),
        "restreindre_support": _essai(cp.restreindre_support, df, ps),
        "att_regression": _essai(cp.att_regression, X, t, y),
        "att_ipw": _essai(cp.att_ipw, t, y, ps),
        "att_appariement": _essai(cp.att_appariement, t, y, ps),
        "att_aipw": _essai(cp.att_aipw, X, t, y, ps),
        "bootstrap": True,  # testé indirectement par les autres
        "courbe_qini": _essai(cp.courbe_qini, y, (y > 0).astype(int), t),
        "valeur_politique": _essai(cp.valeur_politique, np.ones(n), (y > 0).astype(int), t),
        "uplift_par_decile": _essai(cp.uplift_par_decile, y, (y > 0).astype(int), t),
    }


def manquantes(noms: list[str]) -> list[str]:
    dispo = fonctions_disponibles()
    return [n for n in noms if not dispo.get(n, False)]
