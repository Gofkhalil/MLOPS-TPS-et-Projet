# MLflow

Le serveur local utilise la base `mlflow.db` du projet et les artefacts réels dans `mlruns` (`scripts/05_start_mlflow.ps1`, http://127.0.0.1:5001). Trois expériences sont créées par `fundflow.ml.tracking`: régression, classification et risque. Le suivi associe métriques de validation, paramètres, hash du manifeste, features, périodes, commit et modèle sérialisé; les versions reçoivent l'alias `candidate`. L'alias ne veut pas dire production ni certification financière. Le service MLflow Docker isolé est optionnel (`docker compose --profile containerized up mlflow`) et ne contient pas le tracking local.

La fonction active également l'autolog Scikit-learn. Les prédictions et modèles reportés viennent des exécutions chronologiques locales; relancer `py -3.12 -m fundflow.ml.tracking --root .` journalise les artefacts existants. Un vrai serveur HTTP MLflow et la promotion contrôlée sont à vérifier avant usage partagé.
