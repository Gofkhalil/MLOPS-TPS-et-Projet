# Plan d'implémentation FundFlow AI

## Architecture retenue

Un dépôt indépendant, organisé en modules Python : collecteur CKAN, ingestion/parsing Excel, schéma harmonisé, qualité, features/labels, entraînement temporel, suivi MLflow et orchestration Prefect. FastAPI sert les prédictions; Django consomme l'API; PostgreSQL stocke les événements métier. Docker Compose fournit l'environnement local; les manifests Kubernetes ciblent l'API. Expo consomme la même API. `presentation/` reste autonome et affiche uniquement des résultats exportés avec provenance.

## Phases et critères de sortie

1. Initialisation, environnement, instructions et traçabilité du PDF (en cours).
2. Découverte CKAN, collecte immuable, empreintes et inspection réelle des fichiers.
3. Normalisation multi-structures, contrôles bloquants/avertissements, données harmonisées.
4. Features causales et labels exacts J+7, partitions chronologiques, baselines et modèles.
5. DVC, MLflow, registre et quality gates.
6. FLAML et workflows Orange indépendants.
7. Explications SHAP/LIME/InterpretML et robustesse Fairlearn.
8. Prefect, drift et réentraînement contrôlé.
9. API FastAPI sécurisée et contrat prédictif.
10. Docker Compose puis manifests Kubernetes.
11. Application Django branchée à l'API.
12. Client Expo TypeScript.
13. Tests d'intégration et parcours de démonstration.
14. Présentation web immersive avec repli 2D.
15. Documentation, couverture TP et rapport final fondés sur les exécutions réelles.

Les phases dépendant de vraies données attendent l'inspection des fichiers; aucun résultat métier ne sera prérempli.
