# Note de synthèse (1 page) — Former, puis cibler

> À exporter en PDF. Une page maximum. Chaque chiffre avec son IC 95 %.
> Partie B remplie par le membre 5 avec des chiffres **provisoires** (à mettre à jour avec les uplifts définitifs du notebook B1). Partie A : à compléter par les membres 1 à 3.

## 1. Les deux questions
- **Partie A** : le programme NSW a-t-il augmenté les revenus de 1978 de ses bénéficiaires ?
- **Partie B** : à quels clients envoyer l'e-mail promotionnel « Femmes » pour maximiser la marge ?

## 2. Méthodes
- **A** : référence expérimentale (essai randomisé NSW), comparaison naïve avec la CPS, DAG, score de propension et support commun, 4 estimateurs de l'ATT (g-computation, IPW, appariement, AIPW) avec IC bootstrap, test placebo sur re75.
- **B** : lecture de l'A/B test (SRM, CUPED), uplift individuel estimé par 4 méta-apprenants (S, T, X, DR) sur 70 % des clients, évaluation sur les 30 % restants (12 808 clients) : courbes de Qini, calibration par décile, valeur de chaque politique d'envoi (visite = 0,60 $, e-mail = 0,02 $), IC bootstrap du gain.

## 3. Chiffres clés
| Résultat | Estimation | IC 95 % |
|---|---|---|
| ATT expérimental (référence) | … | … |
| Comparaison naïve NSW vs CPS | … | … |
| Meilleur estimateur observationnel | … | … |
| Effet moyen de l'e-mail Femmes sur la visite (test) | +4,5 points (13,1 % de visites en moyenne) | … |
| Meilleur classement (coefficient de Qini) | S-learner 51,2 · règle métier 50,0 · X 47,4 · T 41,3 · DR 40,2 | — |
| Politique recommandée : règle métier (55 % de clients ciblés) | 7 751 $ pour 100 000 clients, soit +549 $ par rapport à l'envoi à tous | [+145 ; +965] $ |

## 4. Limites
- **A** : …
- **B** : le gain du ciblage est faible (≈ 0,5 centime par client) et les écarts entre apprenants sont dans le bruit d'échantillonnage ; résultats estimés sur un seul découpage apprentissage / test, sur deux semaines d'observation, sans mesurer les désabonnements réels (coût de 0,02 $ supposé).

## 5. Deux recommandations
1. **A** : …
2. **B** : cibler les clientes ayant déjà acheté des articles femmes (règle métier), aussi rentable que le ML causal et plus simple à déployer ; valider la politique par un nouvel A/B test (politique ciblée contre envoi à tous) avant de la généraliser.
