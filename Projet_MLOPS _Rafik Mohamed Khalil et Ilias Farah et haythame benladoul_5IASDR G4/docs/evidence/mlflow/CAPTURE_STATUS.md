# État des captures MLflow — 7 décembre 2026

18 captures réussies. Serveur local MLflow 3.18.0 sur le port 5001, démarré avec le script du projet et la base SQLite existante. Captures PNG réalisées dans Edge Chromium via le protocole DevTools. Pour les comparaisons, le panneau latéral est fermé et le défilement visuel des libellés et des valeurs est aligné.

| Capture | Résolution | Contenu et limites |
|---|---:|---|
| [01_experiments.png](01_experiments.png) | 1920 × 1080 | Trois expériences FundFlow et l’expérience Default de MLflow. |
| [02_regression_runs.png](02_regression_runs.png) | 1920 × 1080 | Runs de régression, indicateurs d’état, durées et modèles associés. |
| [03_regression_comparison.png](03_regression_comparison.png) | 1920 × 1080 | Quatre runs du même lot. MAE, RMSE et R² des modèles classiques. MAE FLAML sous sa clé dédiée. |
| [04_flaml_run_overview.png](04_flaml_run_overview.png) | 1920 × 1080 | Run FLAML terminé, durée 4,2 s, identifiant et lien vers la v7. |
| [05_flaml_parameters.png](05_flaml_parameters.png) | 1920 × 1080 | Contrôles réellement journalisés : estimateur XGBoost, budget, graine, validation et empreinte. Le détail des hyperparamètres internes XGBoost est absent. |
| [06_flaml_metrics.png](06_flaml_metrics.png) | 1920 × 1080 | Quatre métriques enregistrées, dont la MAE de validation de 2,503 points de ratio. Aucun RMSE ni R² sur ce run. |
| [07_flaml_artifacts.png](07_flaml_artifacts.png) | 1920 × 1080 | Modèle MLflow journalisé : MLmodel, python_model.pkl, dépendances et exemples. |
| [08_classification_runs.png](08_classification_runs.png) | 1920 × 1080 | F1, précision, rappel et ROC-AUC. Accuracy absente du stockage MLflow. |
| [09_classification_comparison.png](09_classification_comparison.png) | 1920 × 1080 | Deux estimateurs comparés sur 540 lignes de validation. Précision, rappel et ROC-AUC visibles, F1 dans 08. |
| [10_risk_runs.png](10_risk_runs.png) | 1920 × 1080 | Runs du modèle de détection des sorties exceptionnelles. F1, précision, rappel et référence toujours positive. |
| [11_risk_comparison.png](11_risk_comparison.png) | 1920 × 1080 | Deux exécutions de random_forest_risk. Précision et rappel positifs visibles. F1 et référence toujours positive dans 10. |
| [12_autologging.png](12_autologging.png) | 1920 × 1080 | Paramètres et scores d’entraînement issus de sklearn.autolog, complétés par le paramètre explicite autolog_demo. |
| [13_model_registry.png](13_model_registry.png) | 1920 × 1080 | Trois modèles enregistrés avec candidate sur la version 7. |
| [14_regression_versions.png](14_regression_versions.png) | 1920 × 1080 | Versions 1 à 7, alias candidate sur la v7 de régression. |
| [15_model_version_details.png](15_model_version_details.png) | 1920 × 1080 | Version 7, run source FLAML, date d’enregistrement et alias. La fiche ne contient pas de tag de version renseigné. |
| [16_model_signature.png](16_model_signature.png) | 1920 × 2440 | Signature de la version 7 avec les 30 entrées et la sortie float. |
| [17_classification_versions.png](17_classification_versions.png) | 1920 × 1080 | Versions 1 à 7 du modèle Classification, alias candidate sur la v7. |
| [18_risk_versions.png](18_risk_versions.png) | 1920 × 1080 | Versions 1 à 7 du modèle Risk, alias candidate sur la v7. |

Les comparaisons de régression et de classification portent sur le lot du 6 décembre. La validation chronologique couvre 2024–2025. Le test final 2026 reste distinct. Le score de risque n’est pas présenté comme une probabilité calibrée.

Run FLAML de référence : `de18f2de09314c5f9e72030453c649a4`. Run Autologging : `f081503324754cf48a1218d2eb2b6d20`. Pour le risque, la comparaison reprend les deux derniers runs du même estimateur.

## Empreintes SHA-256

```
620e147e82fa45ee584bc8813a43900b749093e31640bccbd3e9a4d3efecc89d  01_experiments.png
3a62cc9e0700a7c7b03792d8843a48f4ee7c0b28da51212d9a8842626f59c9a5  02_regression_runs.png
2bcd78a42dab86ee085c836c4e3c40fd3bf0e554354fc5043ef802e5bf3e28b9  03_regression_comparison.png
2d7d8f39992ce89edd9653f5f9ae8e7616a58da3854f8a88b96dc1b284e7c0d9  04_flaml_run_overview.png
abc4fd769570007933b6ab21c7b8766fc2c9aee84be51230cdb21974f16f8bad  05_flaml_parameters.png
e53e7ff5f25a72b12c5b5be0ee62c7e24e81317f1c63707c2d809d1b223f675d  06_flaml_metrics.png
abb46440201c2da256aee9743ec3cad4c2015ac45704d94493d73a62ac101e2e  07_flaml_artifacts.png
595d04bc1942ed38ea037226dfeba79be642fcb752d7e02a14d27168a728f5da  08_classification_runs.png
76f9207ea6a439754217bec3e0f2b1d68cfcb4fcbee99c213b13693213cf3a26  09_classification_comparison.png
180252fb44a93023a70c94355176cebc1da3d89cba387405ab21da1bf08aa9e2  10_risk_runs.png
f139aa0ef3fd62a81569d36d3a29e16d98c121f8cbf64ee833e941ea722ddce4  11_risk_comparison.png
e5f2ae58ccbc6a7ac749d8b77771a7dffb7c46cc8150022cb389e09656cb1143  12_autologging.png
7f169ed5079eae325202ecf21c64271fe436a825a754e8ff8a2b4d78c5092103  13_model_registry.png
3b45ed42525cd5b9d1fbaae28b33d4b62b306b8d0e2a4a6b174a577cdccf8605  14_regression_versions.png
9a7f1c390bd116611cff04527c15408d1a39e4ed44a49c61068b0edf2ff98951  15_model_version_details.png
881497a24c350a812bdbe7a940881f0712298a57347a043ce4b23a3036a0f892  16_model_signature.png
8423c1434e3aa0a811e0b06d819df4bf6015d9b778f8f77dd87016b34e98bb3a  17_classification_versions.png
370f89e94b37137d882cae8b69705d599844110038c43c690da58f666f1f53c2  18_risk_versions.png
```
