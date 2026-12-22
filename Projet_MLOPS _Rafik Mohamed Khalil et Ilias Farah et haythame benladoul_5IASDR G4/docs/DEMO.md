# Lancer la démonstration FundFlow AI

Ouvrir PowerShell depuis `D:\projects\MLOPS`. Démarrer Docker Desktop, puis lancer les services.

```powershell
.\scripts\07_start_application.ps1
```

- [Tableau analyste](http://localhost:8001/dashboard/). Utiliser `FUNDFLOW_DEMO_ANALYST_USERNAME` et `FUNDFLOW_DEMO_ANALYST_PASSWORD` dans le fichier local `.env`.
- [Centre MLOps](http://localhost:8001/admin/ops/). Utiliser `FUNDFLOW_ADMIN_USERNAME` et `FUNDFLOW_ADMIN_PASSWORD` dans le même fichier.
- [Documentation FastAPI](http://localhost:8000/docs). Pour la prédiction, utiliser la clé serveur locale.

Dans deux fenêtres PowerShell distinctes, lancer les vrais outils locaux s’ils ne répondent plus.

```powershell
.\scripts\05_start_mlflow.ps1
```

```powershell
py -3.12 -m prefect server start --host 127.0.0.1
```

Depuis une autre fenêtre, rejouer la chaîne DVC et Prefect.

```powershell
.\scripts\14_run_full_workflow.ps1
```

- [MLflow](http://localhost:5001/) conserve le suivi et le registre candidat.
- [Run Prefect vérifié](http://localhost:4200/runs/flow-run/89ddf250-f9e5-49ad-a7d4-ab5d1ec2b4ac) montre les huit tâches terminées.
- [Guide Orange](ORANGE_GUIDE.md) fournit les commandes pour ouvrir ou exécuter les cinq workflows.

Pour Expo, vérifier que `EXPO_PUBLIC_API_URL` dans `mobile/.env` utilise l’adresse IPv4 Wi-Fi du PC, sur le port 8000. Mettre le téléphone et le PC sur le même réseau, puis ouvrir le QR avec Expo Go.

```powershell
Set-Location mobile
npx expo start --lan --port 8081
```

Le bundle Android a répondu HTTP 200. L’affichage sur téléphone ou émulateur reste à vérifier. Les outils MLflow et Prefect écoutent sur l’interface locale. Leur accès direct sur le PC est indépendant des permissions du centre Django.

## Preuves

- `presentation/public/screenshots/analyste-refonte.png` et `admin-refonte.png`
- `presentation/public/screenshots/mlflow-2026-12-06.png` et `prefect-2026-12-06.png`
- `presentation/public/screenshots/orange-*.png` et `reports/orange_execution.json`
- `presentation/public/figures/mlflow-validation.png` et fichier de provenance associé
- [Notes, glossaire et questions du jury](SOUTENANCE_SCRIPT.md) et [matrice des TP](TP_COVERAGE.md)
