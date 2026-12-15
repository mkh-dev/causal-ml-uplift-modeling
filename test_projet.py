"""
Tests d'auto-évaluation sur données SIMULÉES : l'effet vrai est connu, on vérifie
que chaque fonction le retrouve.

Lancer un groupe de tests :   python -m pytest -q test_projet.py -k smd
Lancer tous les tests :       python -m pytest -q test_projet.py

Mots-clés par membre :
  membre 1 : moyennes, smd
  membre 2 : propension, support
  membre 3 : att, bootstrap
  membre 4 : srm, cuped, learner
  membre 5 : qini, decile, politique
"""
import numpy as np
import pandas as pd
import pytest

import projet_causal as cp

# ----------------------------------------------------------------------------- données simulées

def _donnees_att(n=4000, tau=1.0, seed=1):
    """Sélection sur observables : x1 augmente à la fois P(T=1) et Y. ATT vrai = tau."""
    rng = np.random.default_rng(seed)
    x1, x2, x3 = rng.normal(size=(3, n))
    e = 1 / (1 + np.exp(-(-1.0 + 0.8 * x1 - 0.5 * x2)))
    t = rng.binomial(1, e)
    y = 2 + 1.0 * x1 + 0.5 * x2 + 0.2 * x3 + tau * t + rng.normal(size=n)
    df = pd.DataFrame({"x1": x1, "x2": x2, "x3": x3, "treat": t, "y": y})
    return df, e


def _donnees_uplift(n=8000, seed=2):
    """A/B test randomisé (e = 0,5) ; effet hétérogène tau(x) = 0,2 si x0 > 0, sinon 0."""
    rng = np.random.default_rng(seed)
    X = pd.DataFrame(rng.normal(size=(n, 3)), columns=["x0", "x1", "x2"])
    t = rng.binomial(1, 0.5, n)
    tau = 0.2 * (X.x0.values > 0)
    y = 0.3 + 0.1 * X.x1.values + tau * t + rng.normal(scale=0.3, size=n)
    return X, t, y, tau


COV = ["x1", "x2", "x3"]

# ----------------------------------------------------------------------------- membre 1

def test_difference_moyennes():
    rng = np.random.default_rng(0)
    n = 3000
    t = rng.binomial(1, 0.4, n)
    y = rng.normal(10, 3, n) + 2.0 * t + rng.normal(0, 2, n) * t  # variances inégales
    df = pd.DataFrame({"y": y, "treat": t})
    r = cp.difference_moyennes(df, y="y", t="treat")
    assert set(r) >= {"estimateur", "effet", "ic_bas", "ic_haut"}
    assert abs(r["effet"] - (y[t == 1].mean() - y[t == 0].mean())) < 1e-9
    assert r["ic_bas"] < 2.0 < r["ic_haut"]
    # largeur attendue d'un IC de Welch (à 5 % près)
    se = np.sqrt(y[t == 1].var(ddof=1) / (t == 1).sum() + y[t == 0].var(ddof=1) / (t == 0).sum())
    assert abs((r["ic_haut"] - r["ic_bas"]) / (2 * 1.96 * se) - 1) < 0.05


def test_smd():
    df = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0, 1.0, 2.0, 3.0, 4.0],
                       "b": [5.0, 6.0, 7.0, 8.0, 1.0, 2.0, 3.0, 4.0],
                       "treat": [1, 1, 1, 1, 0, 0, 0, 0]})
    s = cp.smd(df, ["a", "b"], t="treat")
    assert isinstance(s, pd.Series)
    assert abs(s["a"]) < 1e-12
    assert abs(s["b"] - 4.0 / np.sqrt(5.0 / 3.0)) < 1e-9


def test_smd_pondere():
    df = pd.DataFrame({"a": [0.0, 2.0, 0.0, 2.0], "treat": [1, 1, 0, 0]})
    w = np.array([1.0, 1.0, 3.0, 1.0])  # moyenne pondérée des témoins = 0,5
    s = cp.smd(df, ["a"], t="treat", poids=w)
    assert abs(s["a"] - (1.0 - 0.5) / np.sqrt(2.0)) < 1e-9

# ----------------------------------------------------------------------------- membre 2

@pytest.mark.parametrize("modele,seuil", [("logit", 0.95), ("gbm", 0.7)])
def test_score_propension(modele, seuil):
    df, e = _donnees_att()
    ps = cp.score_propension(df[COV], df.treat.values, modele=modele)
    ps = np.asarray(ps)
    assert ps.shape == (len(df),)
    assert ps.min() > 0 and ps.max() < 1
    assert np.corrcoef(ps, e)[0, 1] > seuil


def test_restreindre_support():
    df = pd.DataFrame({"treat": [1, 1, 0, 0, 0, 0], "v": range(6)})
    ps = np.array([0.3, 0.6, 0.1, 0.3, 0.5, 0.9])
    d, p = cp.restreindre_support(df, ps, t="treat")
    assert d.treat.sum() == 2                       # tous les traités gardés
    assert sorted(d.v.tolist()) == [0, 1, 3, 4]     # témoins dans [0,3 ; 0,6]
    assert len(p) == len(d)
    assert list(d.index) == list(range(len(d)))

# ----------------------------------------------------------------------------- membre 3

def test_att_regression():
    df, _ = _donnees_att()
    naif = df[df.treat == 1].y.mean() - df[df.treat == 0].y.mean()
    assert naif > 1.3  # le naïf est bien biaisé (ATT vrai = 1)
    assert abs(cp.att_regression(df[COV], df.treat.values, df.y.values) - 1.0) < 0.15


def test_att_ipw():
    df, e = _donnees_att()
    assert abs(cp.att_ipw(df.treat.values, df.y.values, e) - 1.0) < 0.2


def test_att_appariement():
    df, e = _donnees_att()
    assert abs(cp.att_appariement(df.treat.values, df.y.values, e) - 1.0) < 0.3


def test_att_aipw():
    df, e = _donnees_att()
    assert abs(cp.att_aipw(df[COV], df.treat.values, df.y.values, e) - 1.0) < 0.15


def test_att_aipw_doublement_robuste():
    """Score FAUX (constant) mais modèle de résultat juste : l'AIPW reste correct."""
    df, _ = _donnees_att()
    faux = np.full(len(df), 0.3)
    assert abs(cp.att_aipw(df[COV], df.treat.values, df.y.values, faux) - 1.0) < 0.15


def test_bootstrap():
    df, _ = _donnees_att(n=2000)
    bas, haut = cp.bootstrap(df, "ipw", n_boot=40, seed=0, y="y", covariables=COV)
    assert bas < haut
    assert bas < 1.0 < haut
    assert haut - bas < 1.5

# ----------------------------------------------------------------------------- membre 4

def test_srm():
    assert cp.test_srm([21000, 21100, 20900]) > 0.3
    assert cp.test_srm([21000, 21000, 19000]) < 1e-6


def test_cuped():
    rng = np.random.default_rng(3)
    n = 5000
    x = rng.normal(size=n)
    t = rng.binomial(1, 0.5, n)
    y = 2 * x + 0.3 * t + rng.normal(size=n)
    r = cp.cuped(y, x, t)
    assert abs(r["effet"] - 0.3) < 0.1
    assert r["ic_bas"] < 0.3 < r["ic_haut"]
    assert 0.7 < r["reduction_variance"] < 0.9


@pytest.mark.parametrize("nom,seuil", [("s_learner", 0.3), ("t_learner", 0.5),
                                        ("x_learner", 0.5), ("dr_learner", 0.5)])
def test_learner(nom, seuil):
    X, t, y, tau = _donnees_uplift()
    n = len(y) * 7 // 10
    pred = np.asarray(getattr(cp, nom)(X.iloc[:n], t[:n], y[:n], X.iloc[n:]))
    assert pred.shape == (len(y) - n,)
    assert abs(pred.mean() - tau[n:].mean()) < 0.05
    assert np.corrcoef(pred, tau[n:])[0, 1] > seuil

# ----------------------------------------------------------------------------- membre 5

def test_qini():
    X, t, y, tau = _donnees_uplift()
    x, q = cp.courbe_qini(tau, y, t)
    assert len(x) == len(q) == len(y) + 1
    assert x[0] == 0 and abs(x[-1] - 1) < 1e-12 and q[0] == 0
    attendu = y[t == 1].sum() - y[t == 0].sum() * (t == 1).sum() / (t == 0).sum()
    assert abs(q[-1] - attendu) < 1e-6
    bon = cp.coefficient_qini(x, q)
    rng = np.random.default_rng(0)
    xa, qa = cp.courbe_qini(rng.normal(size=len(y)), y, t)
    assert bon > 0 and bon > cp.coefficient_qini(xa, qa) + 20


def test_uplift_par_decile():
    X, t, y, tau = _donnees_uplift()
    score = tau + np.random.default_rng(1).normal(scale=0.01, size=len(y))
    d = cp.uplift_par_decile(score, y, t)
    assert list(d.columns[:3]) == ["decile", "uplift_predit", "uplift_observe"]
    assert len(d) == 10
    d = d.sort_values("decile")
    assert d.uplift_predit.iloc[0] > d.uplift_predit.iloc[-1]
    assert d.uplift_observe.iloc[0] - d.uplift_observe.iloc[-1] > 0.1


def test_valeur_politique():
    X, t, y, tau = _donnees_uplift()
    personne = cp.valeur_politique(np.zeros(len(y)), y, t, valeur=0.6, cout=0.02)
    tous = cp.valeur_politique(np.ones(len(y)), y, t, valeur=0.6, cout=0.02)
    assert abs(personne - 0.6 * y[t == 0].mean()) < 1e-9
    assert abs(tous - (0.6 * y[t == 1].mean() - 0.02)) < 1e-9
    cible = cp.valeur_politique((tau > 0).astype(int), y, t, valeur=0.6, cout=0.02)
    assert cible > tous and cible > personne

# ----------------------------------------------------------------------------- fonctions fournies

def test_fournies_poids_et_taille_effective():
    w = cp.poids_att(np.array([1, 0, 0]), np.array([0.5, 0.5, 0.2]))
    assert np.allclose(w, [1.0, 1.0, 0.25])
    assert abs(cp.taille_effective(np.ones(10)) - 10) < 1e-12


def test_fournies_regression_ajustee():
    pytest.importorskip("statsmodels")
    df, _ = _donnees_att()
    r = cp.regression_ajustee(df, "y ~ treat + x1 + x2 + x3")
    assert r["ic_bas"] < 1.0 < r["ic_haut"]
