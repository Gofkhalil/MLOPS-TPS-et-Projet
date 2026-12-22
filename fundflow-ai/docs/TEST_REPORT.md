# Rapport de vérification et résultats (2026-12-05)

## Données et modèles

- Python 3.12.10; scikit-learn, pandas, pyarrow et xlrd installés et utilisés.
- API CKAN officielle inspectée pour 2016–2026; 560 classeurs AMMC récupérés, parsing sans erreur, 3 360 lignes sources et 42 doublons de versions résolus par métadonnées de modification/récupération/SHA-256.
- Dataset canonique : 3 318 lignes, six catégories, 2016-01-04 à 2026-11-20. Les 553 performances manquantes et six flux partiellement manquants sont conservés comme NA.
- Splits temporels : 2 130 lignes train et 540 validation pour les modèles de régression; test 2026 avec 204 cibles. Imputation, normalisation et encodage ajustés uniquement sur train.
- FLAML budgets 5/15/30 s, validation chronologique 2024–2025 : MAE 2,758 / 2,503 / 2,758 points; le budget 15 s sélectionne XGBoost, taille 126 076 octets et latence médiane mesurée 0,162 ms.
- Quality gate : passé; limites 10 MB et 500 ms respectées, comparaison à persistance et références aléatoires positives, sélection sans test. Décision candidate pour revue, jamais promotion automatique production.
- Évaluation test 2026 après sélection : régression `flaml_budget_15s`, n=204, MAE 2,904, RMSE 5,208, R² 0,238; direction `logistic`, F1 0,693, précision 0,598, rappel 0,823, ROC-AUC 0,738; risque RF, F1 0,294, précision 0,357, rappel 0,250.
- Explications recalculées pour le modèle FLAML : permutation sur validation, SHAP et LIME local sur Actions au 2026-11-20. La fidélité du surrogate LIME est limitée; les contributions ne sont pas causales.
- Monitoring PSI généré sur le train et les dernières publications; les variables signalées nécessitent analyse, pas d’action automatique.

## Vérifications applicatives et infrastructure

- `dvc repro` réussi : collect, prepare, train, automl, quality_gate, evaluate; le leaderboard est une dépendance de sélection et le test reste isolé.
- `dvc push` local réussi précédemment (567 objets); cache situé hors du dépôt dans `MLOPS-dvc-cache`.
- MLflow : tracking manuel, autolog et FLAML exécutés; versions candidates pour la régression FLAML, la direction et le risque. Alias `candidate`, pas alias de production.
- Flow Prefect complet exécuté sur un serveur Prefect local : 560 ressources découvertes, 0 téléchargée car déjà présentes, étapes de données, entraînement, gate, test, explication, monitoring et tracking réussies.
- FastAPI TestClient : `/health` 200, prédiction sans `X-API-Key` 401, prédiction authentifiée réelle 200.
- Django `manage.py check` sans erreur; client de test : `/` 200, `/accounts/login/` 200, `/dashboard/` 302 vers connexion.
- Pytest : 7 tests passés après l’intégration FLAML (1 avertissement de dépréciation Starlette/httpx).
- Présentation : `npm run build` réussi; avertissement de bundle supérieur à 500 KB.
- Docker : build réussi; stack Compose API/Django/PostgreSQL/MLflow actuellement démarrée et contrôlée. Ports 8000, 8001 et 5001; API, accueil web et MLflow HTTP 200, prédiction authentifiée HTTP 200. Mot de passe PostgreSQL synchronisé avec le volume persistant, sans effacer de données.
- Orange 3.41 + Orange3-Explain 0.6.11 : cinq `.ows` générés et acceptés par le parseur Orange; pas de validation dans l’interface.
- React Native / Expo : versions alignées Expo 54; `npm install`, `npx tsc --noEmit`, `expo install --check` et bundle Android Metro réussis. Le bundle contient l’URL LAN API configurée. Npm signale 22 vulnérabilités (19 modérées, 3 élevées).
- Secrets locaux : clé API, secret Django et mot de passe PostgreSQL aléatoires dans `.env` (ignoré par Git). Compte admin PostgreSQL créé avec identifiants générés, authentification et dashboard testés (HTTP 200); le mot de passe n’est pas passé aux conteneurs de façon persistante.
- Présentation Vite servie et accessible en HTTP (200); Expo Metro écoute le port 8081 et l’API est joignable sur l’adresse Wi-Fi testée.
- Kubernetes : image chargée dans le cluster kind local `tp-mlops`; déploiement isolé sous namespace `fundflow`, 2/2 réplicas prêts. Health, readiness et prédiction authentifiée répondent via port-forward `127.0.0.1:8002`.
- Orange Canvas : tentative de lancement de l’interface via le binaire de l’environnement isolé; aucun fenêtre contrôlable n’a été exposée. Les cinq workflows `.ows` sont parsés par Orange mais pas graphiquement exécutés.

## Interprétation et réserves

Les mesures sont modestes et ne promettent pas une prévision opérationnelle. La prédiction financière est un indicateur expérimental sur des agrégats, et les probabilités ne sont pas calibrées. Le rappel du score de risque est faible. Les résultats sont sensibles aux petites tailles de séries par catégorie, aux changements de publication et à la dérive observée. Aucune recommandation d’investissement n’est formulée.

## Échecs rencontrés et corrections

- Les tableaux Excel utilisent des colonnes déplacées par les cellules fusionnées; l’extraction se base désormais sur les en-têtes réels.
- La première exécution DVC utilisait Python 3.13 et ne lisait qu’une partie des `.xls`; les commandes pointent maintenant explicitement sur Python 3.12.
- La première exportation MLflow skops refusait certains nœuds arbres; les types de confiance strictement nécessaires sont explicités.
- L’explication permutation n’acceptait pas le wrapper FLAML comme estimateur scikit-learn; elle utilise maintenant un scorer callable explicite et a été relancée avec succès.
- Un volume PostgreSQL ancien conservait un mot de passe différent; le rôle a été mis à jour en place, puis les migrations/login Django ont réussi.
- Le premier bundle Expo utilisait une entrée Router qui cherchait `./index`; une entrée native explicite a été ajoutée et le bundle Android a ensuite compilé.

## Revalidation de finalisation — 2026-12-05

- Exécution de `scripts/14_run_full_workflow.ps1` : `dvc repro` conclut que les stages sont à jour, puis le run Prefect `79bf8315-e572-4eac-823f-a1e122ff72bc` se termine avec 8/8 tâches réussies.
- Interrogation du tracking MLflow local avec `MlflowClient` : FundFlow-Regression 43 runs, FundFlow-Classification 12, FundFlow-Risk 6, trois modèles enregistrés. Le serveur observé est le serveur MLflow local connecté à `mlflow.db`, pas le conteneur Compose optionnel.
- Génération de `presentation/public/figures/mlflow-validation.png` à partir des runs de validation; provenance sauvegardée dans le JSON compagnon. SHA-256 : `aac7b194970f6bebee7cae914d89365e97a51538a13751b5bc7fbf9e3d1a483c`.
- Rebuild de la présentation réussi avec `npm run build` (Vite 7.3.8). Réserve inchangée : chunk JS 578,73 KB minifié, avertissement Vite >500 KB.
- Contrôles HTTP finaux : accueil web 200; `/static/fundflow.css` 200, 4 027 octets; MLflow 200; présentation 5173 200; deck 4200 200. Conteneurs API, web et PostgreSQL en cours d’exécution.
- Les interfaces web et MLflow ont été contrôlées visuellement dans le navigateur; les captures locales sont dans `presentation/public/screenshots/`. Limites maintenues : workflow Orange parse-only faute de fenêtre Canvas contrôlable; app Expo compilée mais pas vérifiée sur un appareil; pas de configuration de production.
