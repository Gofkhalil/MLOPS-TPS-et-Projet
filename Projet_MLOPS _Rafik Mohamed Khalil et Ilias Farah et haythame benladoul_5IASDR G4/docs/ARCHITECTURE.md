# Architecture générale

```mermaid
flowchart LR
  AMMC[AMMC / CKAN] --> COL[Collecteur requests]
  COL --> RAW[data/raw immuable]
  RAW --> PARSE[Parser Excel multi-feuilles]
  PARSE --> QA[Quality gate]
  QA --> CUR[data/processed harmonisé]
  CUR --> DVC[DVC pipeline]
  DVC --> FE[Features causales / labels exacts]
  FE --> SK[Scikit-learn et FLAML]
  SK --> MLF[MLflow Tracking / Registry]
  PREF[Prefect] --> COL
  PREF --> QA
  PREF --> SK
  CUR --> API[FastAPI]
  MLF --> API
  API --> WEB[Django]
  API --> MOB[Expo / React Native]
  MLF --> PRES[Présentation exportée]
```

Les données sont agrégées par catégorie OPCVM. Le déploiement local central est prévu via Docker Compose; Kubernetes sert de démonstration d'inférence. Django et mobile consomment l'API. Les résultats présentés doivent rester accompagnés d'une date, d'un hash source et d'une version de modèle.
