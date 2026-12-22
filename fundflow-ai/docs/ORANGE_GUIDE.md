# Orange Data Mining

L’environnement `.orange-venv` isole Orange du pipeline Python principal. Les tables `.tab` dérivent des splits AMMC. Le manifeste `orange/data/manifest.json` indique les rôles de cible, comptes de lignes et empreintes des fichiers.

Depuis la racine, générer les entrées et les workflows. Relancer la génération après un déplacement du dépôt pour actualiser les chemins locaux.

```powershell
.\.orange-venv\Scripts\python.exe orange/prepare_orange_data.py
.\.orange-venv\Scripts\python.exe orange/generate_workflows.py
.\.orange-venv\Scripts\python.exe -m Orange.canvas orange/workflows/02_regression.ows
```

Vérifier les cinq workflows avec les widgets natifs Qt et générer le rapport de validation.

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
.\.orange-venv\Scripts\python.exe orange/verify_workflows.py
Remove-Item Env:QT_QPA_PLATFORM
```

Le bouton *Test on test data* prend l’entrée dédiée et utilise ici exclusivement la validation 2024–2025. Les scores et les temps du rapport `reports/orange_execution.json` viennent de cette exécution. Le test 2026 reste isolé du choix de modèles.
