# Travaux pratiques MLOps

[Accueil du dépôt](../README.md) · [Résultats](reports/metrics.json) · [Matrice de confusion](reports/confusion.png)

Les TP suivent un cas de détection de fraude sur des transactions synthétiques.

| Sujet | Fichiers |
| --- | --- |
| Génération des données, entraînement et suivi MLflow | [donnees.py](./donnees.py), [run_tp1.ps1](./run_tp1.ps1), [MLproject](./MLproject), [src/](./src/) |
| Pipeline DVC et paramètres | [dvc.yaml](./dvc.yaml), [dvc.lock](./dvc.lock), [params.yaml](./params.yaml) |
| Workflows Orange, AutoML et orchestration | [workflows/](./workflows/), [comparaison TP6](./reports/tp6_comparaison.md), [flow_mlops.py](./flow_mlops.py), [flow_xai.py](./src/flow_xai.py) |
| Explicabilité et évaluation | [MODEL_CARD.md](./MODEL_CARD.md), [reports/](./reports/) |
| Conteneurs et Kubernetes | [fraude-api/](./fraude-api/), [k8s/](./k8s/) |
| TP10 · API FastAPI et tests | [tp10-api/](./tp10-api/) |
| TP11 · API, interfaces web et applications mobiles | [tp11-projet/](./tp11-projet/) |

## Rejouer le pipeline

Depuis le dossier racine du dépôt, sous PowerShell avec Python 3.13 installé.

~~~powershell
Set-Location TPS_MLOPS
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python donnees.py
dvc repro
~~~

Le script de génération recrée le CSV d'entrée. DVC sépare les données d'entraînement et de test, entraîne le modèle et écrit les métriques dans `reports/metrics.json`. Les expériences enregistrées dans la base locale MLflow et le cache DVC sont recréés sur la machine qui exécute les TP.

Pour voir les entraînements du TP1, lancez `.\run_tp1.ps1` depuis TPS_MLOPS, puis `mlflow ui` dans un terminal. Les workflows `.ows` s'ouvrent dans Orange. L'AutoML H2O nécessite Java.

## Lancer les API et les applications

- Depuis fraude-api, lancez `python -m uvicorn api.main:app` pour l'exemple de conteneurisation.
- Depuis tp10-api, lancez `python -m pytest -q` pour les tests. Pour la version protégée, définissez `API_KEY` dans l'environnement avant de lancer `python -m uvicorn api.main_securisee:app`.
- Pour le TP11, définissez `API_KEY` puis lancez `python -m uvicorn api.main:app` depuis tp11-projet/api. Depuis tp11-projet, la variante Flask se lance avec `python -m flask --app web_flask/app.py run --port 5000`. Pour Django, définissez `API_KEY` et `DJANGO_SECRET_KEY`, puis lancez `python manage.py migrate` et `python manage.py runserver 8001` depuis tp11-projet/web_django.
- Les interfaces mobiles sont dans [app_fraude](./tp11-projet/app_fraude/) pour Flutter et [app_mobile](./tp11-projet/app_mobile/) pour Expo. Les API doivent être accessibles depuis l'émulateur ou le téléphone utilisé pour les tests.
