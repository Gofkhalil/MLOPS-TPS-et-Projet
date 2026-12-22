# Notes orales MLflow

## Diapositive 35 — Tracking

Présenter l’expérience comme le dossier d’une tâche et le run comme un essai daté. Ouvrir Autologging et distinguer ses mesures d’entraînement des mesures de validation.

## Diapositive 36 — Validation

Montrer les quatre colonnes. MAE et RMSE quantifient l’erreur, avec plus de poids aux grands écarts pour la RMSE. FLAML journalise sa MAE sous un nom dédié et les autres cellules restent vides. Le test final 2026 est traité séparément.

## Diapositive 37 — Run et traçabilité

Ouvrir les onglets dans l’ordre. Le budget FLAML est de 15 s. La durée affichée par MLflow correspond au run de journalisation. La MAE de validation est de 2,503 points de ratio. Dans les artefacts, montrer python_model.pkl et MLmodel.

## Diapositive 38 — Registre et cycle de vie

Montrer les trois alias candidate, puis le lien de la v7 régression vers le run FLAML et sa signature. Le quality gate est celui de FundFlow. Dérouler le schéma et expliquer qu’un service doit recharger la version approuvée. Simuler le rollback, sans action sur le registre.

## Diapositive 65 — Classification et risque

Lire la comparaison sur les 540 observations de validation. La forêt de classification affiche un ROC-AUC de 0,694, contre 0,672 pour la logistique. Le risque montre deux exécutions du même estimateur. Les scores expérimentaux ne sont pas des probabilités calibrées.

