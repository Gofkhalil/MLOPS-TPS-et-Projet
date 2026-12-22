# Couverture pédagogique des 11 TP

Référence : `MLOps_TP_01_a_11.pdf` (127 pages). L’adaptation remplace les données synthétiques/exemples du support par des publications OPCVM agrégées de l’AMMC. Les mesures d’entraînement/test sont celles consignées dans `TEST_REPORT.md`.

| TP / pages | Notions du support | Adaptation FundFlow | État vérifiable |
|---|---|---|---|
| TP 1, p. 1–6 | Environnement, suivi d’expériences et artefacts | Python 3.12, MLflow local, paramètres, expériences | MLflow et le flow Prefect exécutés; registre candidat créé |
| TP 2, p. 7–14 | Pipeline, quality gate, contrôle des données | collecteur CKAN, parseur réel, règles qualité, gate de modèles | 560 ressources analysées; `dvc repro` et quality gate réussis |
| TP 3, p. 15–19 | Modèles sérialisés, signatures, registre et service | joblib, MLflow pyfunc pour FLAML, alias `candidate`, FastAPI | versions candidates créées; API smoke test authentifié réussi |
| TP 4, p. 20–24 | Versionnement des données et étapes | DVC, `dvc.yaml`, cache local séparé | `dvc repro` et `dvc push` réussis |
| TP 5, p. 25–35 | AutoML, comparaison de budgets et low-code | FLAML chronologique; 5 workflows Orange `.ows` | FLAML exécuté. Cinq workflows Orange natifs exécutés, dont trois évaluations sur validation chronologique |
| TP 6, p. 36–43 | Comparaison, sélection et déploiement d’un modèle AutoML | leaderboard externe validation, gate de latence/taille, test indépendant | FLAML sélectionné; test 2026 exécuté, aucun tuning sur test |
| TP 7, p. 44–51 | Orchestration et exécution de tâches | flows/tâches Prefect collecte → tracking | flow complet passé sur serveur local; aucun déploiement planifié |
| TP 8, p. 52–66 | Explicabilité locale/globale et limites | permutation, SHAP, LIME, Fairlearn par catégorie | rapports produits; fidélité LIME limitée, interprétations non causales |
| TP 9, p. 67–80 | Images Docker, services et orchestration K8s | Dockerfile/Compose, deployment/service et probes K8s | Compose actif. Déploiement kind prêt avec deux réplicas, probes et prédiction vérifiées |
| TP 10, p. 81–101 | Contrat API, validation, sécurité et tests | FastAPI, API key, endpoints santé/données/prédiction | health 200, requête sans clé 401, vraie requête authentifiée 200; limites de débit non vérifiées |
| TP 11, p. 102–127 | Applications web et mobile | dashboard Django protégé, client Expo/React Native, présentation web | Deux tests Django de rôle réussis, dashboard et centre MLOps vérifiés dans le navigateur. TypeScript et bundle Android vérifiés. Essai sur appareil en attente |

## État de vérification

La collecte, le traitement, les expériences, le gate, le suivi, les explications et les parcours HTTP de base ont été exécutés. Les captures du Web, de MLflow, de Prefect et des évaluations Orange sont disponibles. L’essai mobile sur appareil et le déploiement en production restent hors de cette validation locale. Aucun résultat, capture ou déploiement non exécuté n’est présenté comme preuve.
