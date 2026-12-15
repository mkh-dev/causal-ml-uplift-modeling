"""
projet_causal.py — Projet Machine Learning causal : « Former, puis cibler ».

Organisation du fichier
-----------------------
* Section 0 : fonctions FOURNIES (chargement, outils communs). On n'y touche pas
  sauf bug : prévenir le groupe avant de modifier.
* Sections 1 à 5 : une section par membre. Chacun ne modifie QUE sa section,
  ce qui évite les conflits git.

Convention des résultats
------------------------
Les fonctions qui renvoient une estimation avec intervalle renvoient un dict
créé par `resultat(...)` : {"estimateur", "effet", "ic_bas", "ic_haut"}.

Bibliothèques autorisées : numpy, pandas, scikit-learn, statsmodels, scipy,
matplotlib. Pas de bibliothèque causale toute faite.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import KFold, train_test_split

# =============================================================================
# SECTION 0 — FONCTIONS FOURNIES (communes à tout le groupe)
# =============================================================================

DOSSIER_DONNEES = Path(__file__).resolve().parent / "donnees"
URL_HILLSTROM = "https://hillstorm1.s3.us-east-2.amazonaws.com/hillstorm_no_indices.csv.gz"

# Covariables pré-traitement de la partie A (u74, u75 ajoutées au chargement)
COVARIABLES = ["age", "educ", "black", "hisp", "marr", "nodegree", "re74", "re75", "u74", "u75"]


def resultat(estimateur: str, effet: float, ic_bas: float = np.nan, ic_haut: float = np.nan) -> dict:
    """Format commun d'un résultat d'estimation (utilisé par le forest plot)."""
    return {"estimateur": estimateur, "effet": float(effet),
            "ic_bas": float(ic_bas), "ic_haut": float(ic_haut)}


def _ajouter_u(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["u74"] = (df["re74"] == 0).astype(int)
    df["u75"] = (df["re75"] == 0).astype(int)
    return df


def charger_lalonde(dossier: Path | str = DOSSIER_DONNEES) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Charge l'essai NSW (445 lignes) et l'échantillon observationnel
    (185 traités NSW + 15 992 témoins CPS).

    Cherche d'abord donnees/nsw_experimental.csv et donnees/cps_controles.csv ;
    sinon les télécharge via le paquet `causaldata` et les met en cache.
    """
    dossier = Path(dossier)
    f_nsw, f_cps = dossier / "nsw_experimental.csv", dossier / "cps_controles.csv"
    if f_nsw.exists() and f_cps.exists():
        nsw, cps = pd.read_csv(f_nsw), pd.read_csv(f_cps)
    else:
        from causaldata import cps_mixtape, nsw_mixtape  # pip install causaldata
        nsw = nsw_mixtape.load_pandas().data
        cps = cps_mixtape.load_pandas().data
        dossier.mkdir(parents=True, exist_ok=True)
        nsw.to_csv(f_nsw, index=False)
        cps.to_csv(f_cps, index=False)
    colonnes = ["treat", "age", "educ", "black", "hisp", "marr", "nodegree", "re74", "re75", "re78"]
    nsw, cps = nsw[colonnes].copy(), cps[colonnes].copy()
    cps["treat"] = 0
    obs = pd.concat([nsw[nsw.treat == 1], cps], ignore_index=True)
    return _ajouter_u(nsw), _ajouter_u(obs)


def charger_hillstrom(dossier: Path | str = DOSSIER_DONNEES) -> pd.DataFrame:
    """Charge l'A/B test Hillstrom (64 000 clients) ; cache dans donnees/hillstrom.csv."""
    fichier = Path(dossier) / "hillstrom.csv"
    if fichier.exists():
        return pd.read_csv(fichier)
    df = pd.read_csv(URL_HILLSTROM, compression="gzip")
    fichier.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(fichier, index=False)
    return df


def regression_ajustee(df: pd.DataFrame, formule: str, traitement: str = "treat") -> dict:
    """MCO avec erreurs robustes (HC1). Ex. : regression_ajustee(nsw, "re78 ~ treat + age + educ")."""
    import statsmodels.formula.api as smf
    m = smf.ols(formule, data=df).fit(cov_type="HC1")
    bas, haut = m.conf_int().loc[traitement]
    return resultat("Régression ajustée", m.params[traitement], bas, haut)


def matrice_ps(df: pd.DataFrame, covariables: list[str] | None = None) -> pd.DataFrame:
    """Spécification du score de propension : covariables + termes quadratiques
    (âge, éducation, revenus passés en milliers de $). Les indicateurs u74/u75
    sont inclus s'ils figurent dans `covariables`."""
    covariables = COVARIABLES if covariables is None else covariables
    X = df[covariables].astype(float).copy()
    for c in ["age", "educ"]:
        if c in X:
            X[c + "2"] = X[c] ** 2
    for c in ["re74", "re75"]:
        if c in X:
            X[c] = X[c] / 1000
            X[c + "2"] = X[c] ** 2
    return X


def poids_att(t: np.ndarray, ps: np.ndarray) -> np.ndarray:
    """Poids ATT : 1 pour les traités, e/(1-e) pour les témoins."""
    t, ps = np.asarray(t), np.asarray(ps)
    return np.where(t == 1, 1.0, ps / (1 - ps))


def taille_effective(w: np.ndarray) -> float:
    """Taille effective d'échantillon de Kish : (somme w)² / somme w²."""
    w = np.asarray(w, dtype=float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def pipeline_att(df: pd.DataFrame, estimateur: str, y: str = "re78", t: str = "treat",
                 covariables: list[str] | None = None, modele: str = "logit",
                 restreindre: bool = True) -> float:
    """Chaîne complète pour UNE estimation de l'ATT (utilisée par le bootstrap) :
    score de propension -> support commun -> estimateur.
    estimateur ∈ {"regression", "ipw", "appariement", "aipw"}."""
    X = matrice_ps(df, covariables)
    ps = score_propension(X, df[t].values, modele=modele)
    if restreindre:
        df, ps = restreindre_support(df, ps, t=t)
        X = matrice_ps(df, covariables)
    tt, yy = df[t].values, df[y].values
    if estimateur == "regression":
        return att_regression(X, tt, yy)
    if estimateur == "ipw":
        return att_ipw(tt, yy, ps)
    if estimateur == "appariement":
        return att_appariement(tt, yy, ps)
    if estimateur == "aipw":
        return att_aipw(X, tt, yy, ps)
    raise ValueError(f"estimateur inconnu : {estimateur}")


def _reg() -> HistGradientBoostingRegressor:
    """Régresseur de base des méta-apprenants : gradient boosting régularisé."""
    return HistGradientBoostingRegressor(max_iter=150, learning_rate=0.05, max_leaf_nodes=15,
                                         min_samples_leaf=100, l2_regularization=1.0,
                                         random_state=0)


def preparer_uplift(hill: pd.DataFrame, bras: str = "femmes", resultat: str = "visit",
                    test_size: float = 0.3, seed: int = 0):
    """Garde le bras choisi ("femmes" ou "hommes") + le groupe sans e-mail,
    encode les covariables et découpe 70 % / 30 %.
    Renvoie Xa, Xt, ta, tt, ya, yt (X en DataFrame, t et y en np.ndarray)."""
    nom = {"femmes": "Womens E-Mail", "hommes": "Mens E-Mail"}[bras]
    d = hill[hill.segment.isin([nom, "No E-Mail"])].copy()
    t = (d.segment == nom).astype(int).values
    y = d[resultat].values.astype(float)
    X = pd.get_dummies(d[["recency", "history", "mens", "womens", "zip_code", "newbie", "channel"]],
                       columns=["zip_code", "channel"], dtype=float)
    Xa, Xt, ta, tt, ya, yt = train_test_split(X, t, y, test_size=test_size,
                                              random_state=seed, stratify=t)
    return Xa.reset_index(drop=True), Xt.reset_index(drop=True), ta, tt, ya, yt


# =============================================================================
# SECTION 1 — MEMBRE 1 : référence expérimentale et piège observationnel
# Étapes 0, 1, 2 · tests : pytest -q test_projet.py -k "moyennes or smd"
# =============================================================================

def difference_moyennes(df: pd.DataFrame, y: str = "re78", t: str = "treat",
                        nom: str = "Différence de moyennes") -> dict:
    """Différence des moyennes de `y` entre traités (t=1) et témoins (t=0),
    avec IC 95 % de Welch (variances inégales, ddl de Welch-Satterthwaite).
    Renvoie resultat(nom, effet, ic_bas, ic_haut)."""
    # TODO (membre 1)
    raise NotImplementedError


def smd(df: pd.DataFrame, covariables: list[str], t: str = "treat",
        poids: np.ndarray | None = None) -> pd.Series:
    """Différence moyenne standardisée pour chaque covariable :
        (moyenne_traités - moyenne_témoins) / sqrt((var_traités + var_témoins) / 2)
    Les moyennes sont pondérées par `poids` s'il est fourni ; les variances du
    dénominateur restent celles de l'échantillon NON pondéré.
    Renvoie une pd.Series indexée par les covariables."""
    # TODO (membre 1)
    raise NotImplementedError


# =============================================================================
# SECTION 2 — MEMBRE 2 : score de propension et recouvrement
# Étapes 3, 4 · tests : pytest -q test_projet.py -k "propension or support"
# =============================================================================

def score_propension(X: pd.DataFrame | np.ndarray, t: np.ndarray, modele: str = "logit") -> np.ndarray:
    """Estime e(x) = P(T=1 | X=x).
    modele = "logit" : régression logistique peu pénalisée (standardiser X) ;
    modele = "gbm"   : HistGradientBoostingClassifier.
    Renvoie un np.ndarray de probabilités, bornées dans [1e-4, 1 - 1e-4]."""
    # TODO (membre 2)
    raise NotImplementedError


def restreindre_support(df: pd.DataFrame, ps: np.ndarray, t: str = "treat"):
    """Support commun pour l'ATT : garde TOUS les traités, et seulement les
    témoins dont le score est dans [min, max] des scores des traités.
    Renvoie (df_restreint réindexé, ps_restreint)."""
    # TODO (membre 2)
    raise NotImplementedError


# =============================================================================
# SECTION 3 — MEMBRE 3 : estimateurs de l'ATT, bootstrap, placebo
# Étapes 5, 6 · tests : pytest -q test_projet.py -k "att or bootstrap"
# =============================================================================

def att_regression(X, t, y) -> float:
    """g-computation : modèle de E[Y | X, T=0] appris sur les témoins,
    prédit sur les traités ; ATT = moyenne(Y_traités - prédiction)."""
    # TODO (membre 3)
    raise NotImplementedError


def att_ipw(t, y, ps) -> float:
    """IPW pour l'ATT : moyenne des traités - moyenne des témoins pondérée
    par e/(1-e) (poids normalisés)."""
    # TODO (membre 3)
    raise NotImplementedError


def att_appariement(t, y, ps) -> float:
    """Appariement 1 plus proche voisin AVEC remise sur le logit du score :
    chaque traité est apparié au témoin de logit(e) le plus proche."""
    # TODO (membre 3)
    raise NotImplementedError


def att_aipw(X, t, y, ps) -> float:
    """AIPW (doublement robuste) pour l'ATT :
    tau = 1/n1 * somme_i [ T_i (Y_i - m0(X_i)) - (1 - T_i) e/(1-e) (Y_i - m0(X_i)) ]
    où m0 = modèle de E[Y | X, T=0] appris sur les témoins."""
    # TODO (membre 3)
    raise NotImplementedError


def bootstrap(df: pd.DataFrame, estimateur: str, n_boot: int = 200, seed: int = 0,
              **kwargs) -> tuple[float, float]:
    """IC 95 % percentile : rééchantillonne les LIGNES de df avec remise
    (séparément chez traités et témoins), relance pipeline_att(df_b, estimateur,
    **kwargs) — qui ré-estime le score — et renvoie (percentile 2,5 ; 97,5)."""
    # TODO (membre 3)
    raise NotImplementedError


# =============================================================================
# SECTION 4 — MEMBRE 4 : A/B test et méta-apprenants
# Étapes 7, 8 · tests : pytest -q test_projet.py -k "srm or cuped or learner"
# =============================================================================

def test_srm(effectifs, proportions=None) -> float:
    """Test de Sample Ratio Mismatch : khi-deux d'adéquation entre les effectifs
    observés des bras et les proportions prévues (égales par défaut).
    Renvoie la p-value."""
    # TODO (membre 4)
    raise NotImplementedError


def cuped(y, x, t) -> dict:
    """CUPED : y_cv = y - theta (x - moyenne(x)), theta = cov(y, x) / var(x)
    (calculés sur l'échantillon entier). Effet = différence de moyennes de y_cv,
    IC 95 % de Welch. Renvoie
    {"effet", "ic_bas", "ic_haut", "reduction_variance"} où
    reduction_variance = 1 - var(y_cv) / var(y)."""
    # TODO (membre 4)
    raise NotImplementedError


def s_learner(Xa, ta, ya, Xt) -> np.ndarray:
    """Un seul modèle mu(x, t) (t ajouté comme colonne) ; tau(x) = mu(x,1) - mu(x,0).
    Régresseur : _reg(). Renvoie l'uplift prédit sur Xt."""
    # TODO (membre 4)
    raise NotImplementedError


def t_learner(Xa, ta, ya, Xt) -> np.ndarray:
    """mu1 appris sur les traités, mu0 sur les témoins ; tau(x) = mu1(x) - mu0(x)."""
    # TODO (membre 4)
    raise NotImplementedError


def x_learner(Xa, ta, ya, Xt) -> np.ndarray:
    """X-learner : D1 = Y - mu0(X) chez les traités, D0 = mu1(X) - Y chez les
    témoins, régressés sur X (tau1, tau0) ; tau = e*tau0 + (1-e)*tau1,
    e = proportion de traités (connue, randomisation)."""
    # TODO (membre 4)
    raise NotImplementedError


def dr_learner(Xa, ta, ya, Xt, n_plis: int = 2, seed: int = 0) -> np.ndarray:
    """DR-learner : pseudo-résultat AIPW
        phi = mu1 - mu0 + (T - e) / (e (1 - e)) * (Y - mu_T)
    calculé HORS ÉCHANTILLON (validation croisée à n_plis plis : mu0, mu1
    appris sur les autres plis), puis phi régressé sur X. e = proportion de traités."""
    # TODO (membre 4)
    raise NotImplementedError


# =============================================================================
# SECTION 5 — MEMBRE 5 : évaluation de l'uplift et décision
# Étape 9 · tests : pytest -q test_projet.py -k "qini or decile or politique"
# =============================================================================

def courbe_qini(score, y, t) -> tuple[np.ndarray, np.ndarray]:
    """Courbe de Qini sur un échantillon randomisé. Trier par score décroissant ;
    pour les k premiers clients :
        Q(k) = Y_T(k) - Y_C(k) * N_T(k) / N_C(k)
    (Y_T, Y_C : sommes des résultats ; N_T, N_C : effectifs ; Q = 0 si N_C = 0).
    Renvoie (x, q) avec x = k / n de 0 à 1 et q de longueur n + 1 (q[0] = 0)."""
    ordre = np.argsort(-np.asarray(score, dtype=float), kind="stable")   # meilleurs scores d'abord
    y = np.asarray(y, dtype=float)[ordre]
    t = np.asarray(t)[ordre]
    y_t = np.cumsum(y * t)              # résultats cumulés chez les traités ciblés
    y_c = np.cumsum(y * (1 - t))        # résultats cumulés chez les témoins ciblés
    n_t = np.cumsum(t)
    n_c = np.cumsum(1 - t)
    # gain incrémental : traités - témoins remis à l'échelle des traités
    q = np.where(n_c > 0, y_t - y_c * n_t / np.maximum(n_c, 1), 0.0)
    n = len(y)
    return np.arange(n + 1) / n, np.concatenate([[0.0], q])


def coefficient_qini(x, q) -> float:
    """Aire entre la courbe de Qini et la diagonale (ciblage aléatoire, de 0 à q[-1]),
    calculée par la méthode des trapèzes. > 0 : mieux que le hasard."""
    x, q = np.asarray(x, dtype=float), np.asarray(q, dtype=float)
    ecart = q - x * q[-1]               # courbe - diagonale du ciblage aléatoire
    return float(np.sum((ecart[1:] + ecart[:-1]) / 2 * np.diff(x)))


def uplift_par_decile(score, y, t, n: int = 10) -> pd.DataFrame:
    """Calibration : découpe en n groupes de score (décile 1 = scores les plus
    hauts) ; pour chacun, uplift prédit moyen et uplift observé
    (moyenne traités - moyenne témoins).
    Colonnes : "decile", "uplift_predit", "uplift_observe"."""
    d = pd.DataFrame({"score": np.asarray(score, dtype=float),
                      "y": np.asarray(y, dtype=float), "t": np.asarray(t)})
    rang = d["score"].rank(method="first", ascending=False)       # 1 = meilleur score
    d["decile"] = pd.qcut(rang, n, labels=range(1, n + 1)).astype(int)
    lignes = []
    for dec, g in d.groupby("decile"):
        observe = g.loc[g.t == 1, "y"].mean() - g.loc[g.t == 0, "y"].mean()
        lignes.append({"decile": dec, "uplift_predit": g["score"].mean(),
                       "uplift_observe": observe, "n": len(g)})
    return pd.DataFrame(lignes)


def valeur_politique(envoyer, y, t, valeur: float = 0.60, cout: float = 0.02) -> float:
    """Valeur moyenne PAR CLIENT d'une politique d'envoi (envoyer : 0/1 par client),
    estimée sur l'échantillon test randomisé par pondération :
        V = valeur * moyenne[ envoyer*T*Y/e + (1-envoyer)*(1-T)*Y/(1-e) ] - cout * moyenne(envoyer)
    avec e = proportion de traités."""
    s = np.asarray(envoyer, dtype=float)
    y, t = np.asarray(y, dtype=float), np.asarray(t)
    e = t.mean()                        # probabilité d'envoi connue (randomisation)
    # on ne garde que les clients dont le bras tiré au sort coïncide avec la décision
    resultat_politique = s * t * y / e + (1 - s) * (1 - t) * y / (1 - e)
    return float(valeur * resultat_politique.mean() - cout * s.mean())
