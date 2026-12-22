# Application Web Django

Le site contient une landing page, un tableau de bord authentifié Django et un graphique de l’historique fourni par FastAPI. Il n'importe pas les modèles ML. Le lancement prêt à l’emploi est `scripts/07_start_application.ps1`, qui démarre API, web et PostgreSQL via Compose sur les ports 8000 et 8001. Le compose local monte `web/` et utilise `runserver --insecure` avec `DEBUG=0` pour servir la feuille statique du dashboard.

Docker Compose branche PostgreSQL; lancement local sans `DATABASE_URL` utilise SQLite de développement. La connexion administrateur générée est conservée localement dans `.env`. En dev, utiliser l’API sur `http://127.0.0.1:8000` et le web sur `http://127.0.0.1:8001`.
