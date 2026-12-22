# Installation Windows 11

1. Python 3.12, Git et Docker Desktop sont requis. Le Python 3.13 présent par défaut n'est pas utilisé par les scripts.
2. `scripts/01_install.ps1` crée `.venv` puis installe les dépendances ML/MLOps/XAI. Orange dispose de `.orange-venv` séparé via `scripts/install_orange.ps1`.
3. `scripts/02_collect_data.ps1`, `03_prepare_data.ps1`, `04_train_models.ps1` exécutent la chaîne locale.
4. Copier `.env.example` vers `.env`, remplacer les secrets; lancer `docker compose up --build`. API : 8000, Django : 8001, MLflow : 5000. PostgreSQL utilise un volume Docker persistant.
5. Créer un utilisateur web par `docker compose exec web python web/manage.py createsuperuser` après migration.

La collecte refuse de fabriquer des données; les ressources indisponibles sont notées et les versions déjà téléchargées préservées.
