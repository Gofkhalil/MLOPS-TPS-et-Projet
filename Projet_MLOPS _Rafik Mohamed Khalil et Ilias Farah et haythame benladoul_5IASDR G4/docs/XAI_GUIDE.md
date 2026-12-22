# Explicabilité et robustesse

Le calcul disponible mesure l'importance par permutation sur la validation chronologique, avec score négatif de MAE. Il sera exécuté via `fundflow.ml.explain`. Le résultat exprime une dégradation prédictive associée à la permutation, pas une cause.

`fundflow.ml.robustness` utilise Fairlearn pour les rappels, taux de faux positifs/négatifs, précision et taux d'alerte par catégorie. Il s'agit de robustesse entre groupes financiers; les catégories OPCVM ne sont pas des groupes démographiques protégés.

SHAP et LIME sont installés comme extras et peuvent fournir des explications locales/globales supplémentaires. Les explications locales en production, les scénarios contrefactuels cohérents et la stabilité multi-graines doivent encore être finalisés.
