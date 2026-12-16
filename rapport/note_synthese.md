# Note de synthèse (1 page) — Former, puis cibler

> À exporter en PDF. Une page maximum. Chaque chiffre avec son IC 95 %.

## 1. Les deux questions
- **Partie A** : le programme NSW a-t-il augmenté les revenus de 1978 de ses bénéficiaires ?
- **Partie B** : à quels clients envoyer l'e-mail promotionnel « Femmes » pour maximiser la marge ?

## 2. Méthodes
- **A** : référence expérimentale (essai randomisé NSW), comparaison naïve avec la CPS, DAG, score de propension et support commun, 4 estimateurs de l'ATT (g-computation, IPW, appariement, AIPW) avec IC bootstrap (200 réplications, score ré-estimé à chaque fois), test placebo sur re75.
- **B** : lecture de l'A/B test (SRM, CUPED), uplift individuel estimé par 4 méta-apprenants (S, T, X, DR) sur 70 % des clients, évaluation sur les 30 % restants (12 808 clients) : courbes de Qini, calibration par décile, valeur de chaque politique d'envoi (visite = 0,60 $, e-mail = 0,02 $), IC bootstrap du gain.

## 3. Chiffres clés
| Résultat | Estimation | IC 95 % |
|---|---|---|
| ATT expérimental (référence) | +1 794 $ | [474 ; 3 115] $ |
| Comparaison naïve NSW vs CPS | −8 498 $ | [−9 648 ; −7 347] $ |
| Estimateurs observationnels sur le support commun | régression +1 600 $ · IPW +1 604 $ · appariement +1 555 $ · AIPW +1 388 $ | régression [208 ; 2 762] $ · IPW [128 ; 2 951] $ |
| Test placebo sur re75 (devrait être nul) | IPW −1 437 $ · AIPW −1 540 $ ; essai +265 $ | IPW [−2 480 ; −504] $ ; essai [−335 ; 865] $ |
| Effet moyen de l'e-mail Femmes sur la visite | +4,5 points | [+3,9 ; +5,2] points |
| Meilleur classement (coefficient de Qini) | S-learner 51,2 · règle métier 50,0 · X 47,4 · T 41,3 · DR 40,2 | — |
| Politique recommandée : règle métier (55 % de clients ciblés) | 7 751 $ pour 100 000 clients, soit +549 $ par rapport à l'envoi à tous | [+145 ; +965] $ |

## 4. Limites
- **A** : l'identification repose sur l'absence de confusion cachée (la motivation n'est pas observée) ; le test placebo échoue quand on n'ajuste que sur 1974, signe d'une sélection liée au creux de revenus de 1975 ; peu de témoins comparables (taille effective ≈ 106), d'où des IC larges.
- **B** : le gain du ciblage est faible (≈ 0,5 centime par client) et les écarts entre apprenants sont dans le bruit d'échantillonnage ; résultats estimés sur un seul découpage apprentissage / test, sur deux semaines d'observation, sans mesurer les désabonnements réels (coût de 0,02 $ supposé).

## 5. Deux recommandations
1. **A** : le programme augmente les revenus (environ +1 800 $) ; évaluer ce type de programme par tirage au sort quand c'est possible, sinon ajuster au minimum sur les revenus des deux années précédentes et publier des tests de robustesse (placebo, plusieurs estimateurs).
2. **B** : cibler les clientes ayant déjà acheté des articles femmes (règle métier), aussi rentable que le ML causal et plus simple à déployer ; valider la politique par un nouvel A/B test (politique ciblée contre envoi à tous) avant de la généraliser.
