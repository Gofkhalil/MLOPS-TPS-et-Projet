# FundFlow AI

[Accueil du dépôt](../README.md) · [Soutenance PDF](output/pdf/FundFlow-AI-Soutenance.pdf) · [Présentation HTML](livrables/)

Plateforme MLOps expérimentale pour explorer et prévoir les flux OPCVM agrégés publiés par l’AMMC. Elle ne formule pas de recommandations d’investissement.

## État du projet

Le pipeline de données, les modèles, l’API, le suivi et les interfaces sont décrits dans [PROGRESS.md](PROGRESS.md) et [docs/TEST_REPORT.md](docs/TEST_REPORT.md). Les données et modèles sont suivis par DVC et exclus de Git; le remote local configuré est `../MLOPS-dvc-cache`.

## Démarrage local

Pour consulter les diapositives hors ligne, téléchargez le [fichier HTML](livrables/) et ouvrez-le dans votre navigateur.

Docker Desktop doit être lancé. Dans PowerShell, depuis le dossier `Projet_MLOPS _Rafik Mohamed Khalil et Ilias Farah et haythame benladoul_5IASDR G4` :

```powershell
.\scripts\07_start_application.ps1
```

Ouvrir l’accueil web sur `http://127.0.0.1:8001`; le dashboard demande une connexion. Les identifiants administrateur générés sont dans le fichier local `.env` (ne pas le partager). L’API et sa documentation sont sur `http://127.0.0.1:8000/docs`.

Dans d’autres fenêtres PowerShell, les commandes suivantes démarrent les interfaces optionnelles :

```powershell
.\scripts\05_start_mlflow.ps1       # http://127.0.0.1:5001, données du mlflow.db local
.\scripts\08_start_mobile.ps1       # Expo Go; même réseau Wi-Fi que le PC
```

Pour rejouer tout le pipeline DVC et le flow Prefect, utiliser `scripts/14_run_full_workflow.ps1`. La page Prefect locale est `http://127.0.0.1:4200`. Pour arrêter la stack Docker : `docker compose down`.

## Environnement Python

Python 3.12 est ciblé. Depuis PowerShell :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,mlops,xai]"
```

Les versions vérifiées sont consignées dans `requirements-lock.txt`. Orange dispose de l’environnement isolé `.orange-venv`.

## Collecte, préparation et entraînement

```powershell
py -3.12 -m fundflow.data.collector --root . --start-year 2016 --end-year 2026
py -3.12 -m fundflow.data.prepare --root .
py -3.12 -m fundflow.ml.run --root .
py -3.12 -m fundflow.ml.automl --root . --budgets 5 15 30
py -3.12 -m fundflow.ml.quality_gate --root .
py -3.12 -m fundflow.ml.evaluate_test --root .
```

Pour rejouer le pipeline reproductible et sauvegarder les objets vers le remote DVC local :

```powershell
dvc repro
dvc push
```

Les fichiers originaux contiennent leur SHA-256 dans `data/reference/download_manifest.json`. Les fichiers illisibles sont conservés avec leurs erreurs de parsing.

## API

```powershell
$env:FUNDFLOW_API_KEY = "<secret-long-unique>"
uvicorn fundflow.api.main:app --reload
```

Health : `http://127.0.0.1:8000/health`; OpenAPI : `http://127.0.0.1:8000/docs`. L’inférence exige `X-API-Key` et des artefacts évalués présents.

## Interfaces et suivi


- Application mobile : `scripts/08_start_mobile.ps1`; Expo Go se connecte au Metro sur le réseau local. `mobile/.env` définit `EXPO_PUBLIC_API_URL` vers l’API du PC; remplacer l’adresse si le Wi-Fi change.
- Dashboard : `scripts/07_start_application.ps1`.
- MLflow : `scripts/05_start_mlflow.ps1` ouvre le tracking du projet sur le port 5001. Le service MLflow Docker isolé est optionnel et désactivé par défaut.
- Guides détaillés et précautions : `docs/`.

## Source

Source officielle : [Portail Open Data du Maroc — AMMC](https://www.data.gov.ma/data/fr/organization/ammc), API CKAN `https://data.gov.ma/data/api/3/action/`. Les métadonnées précisent la licence ODbL; conserver l’attribution et la provenance. Les observations sont agrégées par catégorie.
