# Démonstration finale FundFlow AI

## Ouvrir le projet

- [Marché](http://localhost:8001/dashboard/) et [Prediction Lab](http://localhost:8001/lab/) depuis le PC.
- [Supervision](http://localhost:8001/admin/ops/) avec le compte administrateur.
- [Historique](http://localhost:8001/lab/history/) pour consulter, comparer, rejouer et exporter les tests du compte connecté.
- [Interface mobile sur PC](http://127.0.0.1:8084/) après lancement du service `mobile`. Générer un code sur [Connecter le mobile](http://localhost:8001/lab/mobile/), puis saisir ses six chiffres dans **Tester** et lancer la prédiction. Le code expire après 5 minutes et ne sert qu’une fois. La session mobile dure ensuite 30 minutes.

## Rejouer devant le jury

1. Dans **Historique**, choisir **Actions**, **20 novembre 2026**, puis lancer la prédiction. Montrer la date cible, les trois sorties et l’identifiant de requête.
2. Dans **Simulation What-If**, saisir **5 000 000 000 MAD** de souscriptions en conservant la même observation. Comparer la sortie initiale et le scénario hypothétique. Les valeurs AMMC sont conservées.
3. Sélectionner **Contributions SHAP** et lancer le calcul. Examiner la référence, le graphique en cascade et la liste des contributions. Pour LIME, lire le R² du modèle local avant d’interpréter le résultat.
4. Dans **Backtesting**, sélectionner **Actions**, **1er janvier au 20 novembre 2026**, **Régression**. Les 34 cibles exactes observées forment une fenêtre d’une seule catégorie. Le R² de cette fenêtre est négatif.
5. Dans **Importer un fichier**, télécharger l’exemple CSV, contrôler l’aperçu, exécuter puis exporter. L’historique appartient au compte.

Scénario de secours si un service répond mal : afficher le PDF et les captures du dossier `output/soutenance/captures/`, en précisant au jury qu’elles proviennent d’exécutions enregistrées.

## Relancer

Depuis `D:\projects\MLOPS`, exécuter `.\scripts\start_fundflow.ps1` pour afficher la liste. Lancer chaque serveur dans sa propre fenêtre PowerShell et la laisser ouverte. Docker Desktop doit être démarré pour `docker` et `mobile`.

| Commande PowerShell | Interface |
| --- | --- |
| `.\scripts\start_fundflow.ps1 mobile` | [Interface mobile sur PC](http://127.0.0.1:8084/) |
| `.\scripts\start_fundflow.ps1 prefect` | [Prefect](http://127.0.0.1:4200/) |
| `.\scripts\start_fundflow.ps1 mlflow` | [MLflow](http://127.0.0.1:5001/) |
| `.\scripts\start_fundflow.ps1 orange` | Orange Data Mining sur Windows |
| `.\scripts\start_fundflow.ps1 soutenance` | Soutenance HTML V4 dans le navigateur |
| `.\scripts\start_fundflow.ps1 vite` | [Présentation Vite](http://127.0.0.1:5173/) |
| `.\scripts\start_fundflow.ps1 docker` | [Django](http://127.0.0.1:8001/dashboard/), [FastAPI](http://127.0.0.1:8000/docs) et PostgreSQL |

Le lanceur mobile réutilise l’export existant. Après une modification de l’interface, exécuter `.\scripts\16_start_mobile_pc.ps1 -BuildExport` pour le reconstruire. Pour ouvrir un fichier Orange directement, exécuter `.\scripts\17_start_orange.ps1 -Workflow orange/workflows/02_regression.ows`. Le lanceur Prefect démarre le serveur seul. Le lanceur MLflow réutilise le serveur actif ou la base `mlflow.db` existante.

## Vérifications et portée

- Tests Python : 7 réussis. Django : 5 réussis, dont rôles, isolation, validation XLSX et accès mobile par code.
- Tests intégrés : les cinq modes, l’import CSV, une saisie négative refusée, le rejeu, l’export et l’inférence dans Expo Web ont été exécutés. L’installation iOS native reste à vérifier.
- Le parcours Expo prend en charge l’historique, la saisie manuelle, le What-If et SHAP/LIME. L’import et le backtesting restent accessibles depuis le Lab Web.
- Le run Prefect `wise-cuttlefish` et les deux réplicas Kubernetes ont été revérifiés. `dvc status` signale des sorties modifiées depuis le verrou, après les exécutions du workflow.
- Les rapports de risque et de dérive justifient une analyse humaine. Les résultats restent expérimentaux.

## Soutenance

Le PowerPoint éditable contient 45 diapositives avec notes. Le PDF de la même composition conserve le texte sélectionnable. Les captures des applications et des outils sont issues du projet exécuté. Le support pédagogique détaillé est dans [la matrice des onze TP](TP_COVERAGE.md).
