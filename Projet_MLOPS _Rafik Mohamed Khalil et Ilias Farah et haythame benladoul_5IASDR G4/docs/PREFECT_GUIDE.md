# Prefect

`fundflow/orchestration/flows.py` relie la collecte, la préparation/validation, l'entraînement, l'évaluation, l'explicabilité, le monitoring et le tracking MLflow. Un quality gate données arrête le flux si les contrôles échouent. Les collectes identiques utilisent les métadonnées `last_modified` et l'empreinte locale pour éviter de retélécharger les classeurs inchangés.

Lancer le serveur local avec `scripts/06_start_prefect.ps1`. Le calendrier décrit ci-dessous concerne le déploiement de veille AMMC.
# Veille automatique des publications AMMC

Dans deux fenêtres PowerShell ouvertes à la racine du projet :

```powershell
.\scripts\start_fundflow.ps1 prefect
.\scripts\18_start_publication_watch.ps1
```

La seconde commande enregistre et exécute le déploiement Prefect `catalogue-toutes-les-6-heures`. Laisser le serveur et le processus de veille ouverts. Depuis le tableau Prefect, le bouton Run permet de lancer le même déploiement immédiatement.

La veille interroge CKAN pour l'année courante et la précédente. Elle réutilise le cache brut, compare les SHA-256 des ressources et prépare les fichiers modifiés dans `data/publication_watch/`. Une erreur de collecte, de parsing ou de qualité fait échouer le contrôle. Le marqueur `prepared.sha256` identifie le dernier lot préparé avec succès. L'API applicative continue d'utiliser les données et modèles de référence. Une correction distante sans changement de l'URL ou de la date de modification peut rester invisible au cache.

### Comparaison et réentraînement des candidats

Pour un passage immédiat, lancer `.\scripts\18_start_publication_watch.ps1 -Once`. Le même flow traite aussi un lot déjà préparé qui attend encore son entraînement. Un verrou local protège les appels simultanés. Le fichier `completed.json` évite de réentraîner un lot terminé. En cas d'interruption après l'entraînement, le rapport permet de reprendre l'archivage MLflow.

1. Pour chaque catégorie, une observation devient évaluable lorsque le classeur daté exactement de J+7 fournit son flux. La veille utilise les lignes étiquetées des anciens splits train et validation et les nouveaux couples à partir de la dernière publication du jeu figé. Les couples du test historique restent exclus. Les seuils de risque par catégorie restent ceux de l'entraînement historique pour comparer la même définition d'événement.
2. La comparaison réserve jusqu'aux huit dates d'observation récentes du nouveau suivi. Elle entraîne trois candidats avec les algorithmes et hyperparamètres du projet. Les dates cibles de cet entraînement précèdent strictement la première date de comparaison. Elle mesure la MAE, la ROC-AUC de direction et le F1 positif de risque sur les mêmes lignes pour le candidat et le modèle servi. La persistance, l'AUC du hasard et le F1 du prédicteur toujours positif servent aussi de repères. Une seule classe rend la ROC-AUC indéfinie.
3. Après la mesure, un ajustement final intègre toutes les nouvelles cibles connues. Les métriques du tableau concernent le candidat évalué avant cet ajustement. Au lot suivant, la veille mesure aussi le candidat final du lot précédent si de nouvelles cibles sont observables après son entraînement. Cette mesure rétrospective utilise les publications disponibles au moment du contrôle.
4. Le rapport conserve la décision. Une revue exige au moins quatre dates, des performances au moins égales aux trois modèles de référence, le dépassement des trois baselines et le respect des seuils de taille et de latence du projet. Quatre dates constituent un minimum configurable dans `params.yaml`. Un candidat admissible attend une décision humaine de déploiement.
5. Ouvrir l'expérience **FundFlow-Veille-AMMC** dans MLflow pour consulter les métriques et télécharger les trois modèles réentraînés, le manifeste source, les observations et les prédictions comparées. Le fichier `data/publication_watch/latest.json` contient l'identifiant du run et le chemin du dernier rapport. Le PC, le serveur Prefect et le processus de veille doivent fonctionner pour exécuter le calendrier.
