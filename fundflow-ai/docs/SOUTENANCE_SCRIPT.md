# Script de soutenance — FundFlow AI

Projet MLOps · Rafik Mohamed Khalil et Ilias Farah · Année universitaire 2026–2027

> Les notes ci-dessous sont aussi intégrées aux notes du présentateur dans le diaporama. Les chiffres proviennent des rapports du dépôt; les scores restent expérimentaux.

## Trame et notes slide par slide

### 1. FundFlow AI

- Projet MLOps
- Réalisé par Rafik Mohamed Khalil et Ilias Farah
- Encadré par : ........................................
- Année universitaire 2026–2027

Présenter FundFlow AI comme un projet d’ingénierie MLOps appliqué aux publications OPCVM marocaines. L’objectif de la soutenance est de montrer la chaîne complète, depuis la source AMMC jusqu’aux applications, et les limites mesurées. Transition : annoncer le plan de présentation.

### 2. Un parcours du marché aux applications

- Contexte, besoin et objectif métier
- Données, préparation et modélisation
- Versionnement, orchestration et explicabilité
- Déploiement, interfaces et évaluation

Situer les onze parties demandées et signaler que chaque chiffre est issu des rapports du dépôt. La présentation suit le cycle de vie : comprendre, construire, contrôler, servir et surveiller. Transition : commencer par le contexte marocain.

### 3. Un marché documenté par des publications périodiques

- Périmètre : OPCVM agréés et catégories financières
- Source métier : AMMC publiée sur data.gov.ma
- Un historique hebdomadaire pour suivre actifs et flux

L’AMMC est l’autorité marocaine de régulation du marché des capitaux. Un OPCVM est un portefeuille collectif investi selon une politique donnée. Nous travaillons sur des agrégats par catégorie financière, sans classement démographique. Source : dictionnaire métier FundFlow et AMMC/data.gov.ma.

### 4. Quatre notions métier avant les modèles

- Actif net : valeur agrégée des actifs du fonds
- Souscription : apport de capitaux par les porteurs
- Rachat : retrait demandé par les porteurs
- Flux net : souscriptions moins rachats

Distinguer variation d’actifs et flux : les actifs nets peuvent aussi changer sous l’effet de marché. Dans FundFlow, le flux net est construit à partir des montants publiés, puis ramené à un ratio pour la cible modèle. Transition : cette mesure motive le besoin de suivi.

### 5. Passer du suivi manuel à un cycle reproductible

- Publications dans plusieurs fichiers et formats
- Comparaison manuelle difficile à rejouer
- Besoin d’évaluer sans mélanger les périodes
- Un pipeline traçable relie donnée, modèle et service

La difficulté n’est pas seulement de calculer une prévision. Il faut savoir quelle publication et quelle version de données ont alimenté le modèle, avec quelle validation et quelles règles de décision. Source : architecture et règles AGENTS.md.

### 6. Question de recherche et objectif

- Peut-on estimer le flux net de la publication suivante ?
- Peut-on classifier une direction et un épisode exceptionnel ?
- Évaluer l’apport hors échantillon temporel
- Rendre l’analyse reproductible et inspectable

Le périmètre comprend une cible de régression, une classification directionnelle et un score de sorties exceptionnelles. L’évaluation 2026 est indépendante et ne sert pas au réglage. Transition : montrer l’architecture qui encadre les tâches.

### 7. Architecture fonctionnelle de FundFlow

- Collecte AMMC → préparation et validation
- Features temporelles → modèles et quality gate
- DVC + MLflow + Prefect pour tracer le cycle
- FastAPI → Django et client mobile

Décrire le flux de gauche à droite. DVC relie les entrées et sorties du pipeline de données; MLflow trace les expériences et versions; Prefect orchestre l’exécution; FastAPI expose les prédictions; les interfaces consomment les services selon les rôles. Aucun modèle candidat n’est promu automatiquement.

### 8. Des garde-fous dès la conception

- Cible au prochain rapport prévu, à J+7 dans l’historique
- Partition chronologique train / validation / test
- Jeu 2026 réservé à l’évaluation finale
- Aucune recommandation d’investissement

Le calendrier d’entraînement respecte le signal hebdomadaire présent dans les données et calcule la cible sur la publication suivante définie par le pipeline. Le test reste isolé jusqu’à l’évaluation. La règle métier interdit les recommandations financières.

### 9. Une base réelle, versionnée et vérifiable

- 560 ressources Excel de l’AMMC
- 3 318 observations agrégées
- Six catégories financières
- Manifeste source et hashes SHA-256

Les chiffres proviennent du manifeste local et du rapport de collecte. L’historique couvre 2016-01-04 à 2026-11-20. Les fichiers sources sont conservés séparément des dérivés préparés. Source : PROGRESS.md, data/reference/download_manifest.json, orange/data/manifest.json.

### 10. De data.gov.ma à une table analytique

- Découverte du jeu OPCVM et de ses ressources
- Téléchargement et contrôle des classeurs
- Harmonisation des colonnes et unités
- Agrégation par date et catégorie

Le collecteur CKAN a analysé 560 ressources; les téléchargements et parsings sont suivis avec provenance. Les tables consolidées servent à la modélisation, mais ne remplacent jamais les sources brutes. Transition : préciser les validations qualité.

### 11. Les variables résument le marché récent

- Montants et ratios de souscriptions/rachats
- Actifs nets et évolutions publiées
- Retards, moyennes et volatilité des flux
- Catégorie et calendrier de publication

Le feature engineering crée des variables retardées et des fenêtres historiques. Les transformations ne doivent pas utiliser le futur par rapport à l’observation. Les groupes sont les catégories OPCVM financières. Source : rapports features et schéma orange/data/manifest.json.

### 12. Une séparation alignée sur le temps

- Train : 2016–2023
- Validation : 2024–2025
- Test isolé : 2026, 204 observations
- Aucun réglage sur le test

Expliquer pourquoi un tirage aléatoire surestimerait la généralisation sur une série temporelle. Les observations et leurs cibles test appartiennent à la période test. La validation sélectionne les modèles; le test final donne l’estimation hors période. Source : reports/test_metrics.json.

### 13. Trois tâches, trois métriques de décision

- Régression du ratio de flux net
- Classification de direction
- Détection exploratoire de sorties exceptionnelles
- Baselines pour juger la valeur ajoutée

Définir le rôle du Machine Learning : estimer une fonction à partir d’exemples historiques. La régression prédit un nombre; la classification prédit une classe; une alerte de risque est un score exploratoire. Transition : distinguer modèles et objectifs.

### 14. Régression : prédire un ratio de flux

- Cible : label_net_flow_ratio_pct
- Baseline de persistance comparée
- Sélection sur MAE de validation
- FLAML budget 15 s retenu par le quality gate

La baseline de persistance reporte le dernier signal disponible. Le modèle FLAML a été retenu car il passe les règles de validation et donne la meilleure MAE parmi les candidats admissibles. La cible reste un ratio, ensuite traduit en montant côté application avec une convention documentée.

### 15. Direction et sorties exceptionnelles

- Régression logistique pour la direction
- Random Forest pour l’épisode exceptionnel
- Seuil de risque fixé à partir du train
- Probabilités non calibrées, à examiner

Le modèle directionnel est une régression logistique sélectionnée selon ROC-AUC de validation. Le score d’événement rare utilise Random Forest, avec seuil construit sur le train. Les scores ne sont pas calibrés et le F1 du risque reste faible; ne pas les présenter comme décisions automatiques.

### 16. FLAML explore un budget borné

- AutoML automatise une recherche de configurations
- Le budget réduit le coût d’exploration
- Le protocole reste chronologique
- Le choix final dépend du quality gate

FLAML automatise le choix d’algorithmes et d’hyperparamètres sous une limite de temps. Ici, le budget de 15 secondes concerne la recherche; le modèle sélectionné est ensuite évalué sur des jeux séparés. Source : artefacts AutoML et quality_gate.json.

### 17. Orange : explorer en low-code

- Les widgets rendent les étapes visibles
- Fichiers de train et validation explicites
- Cibles séparées pour régression, direction et risque
- Workflows .ows reliés aux données réelles

Les cinq workflows Orange ont tourné avec leurs widgets natifs. La régression compare deux modèles entraînés sur 2 130 lignes et évalués sur 540 lignes de validation 2024–2025. Le test 2026 reste isolé. Source : reports/orange_execution.json.

### 18. Industrialiser les expériences sans masquer les preuves

- Git décrit le code
- DVC décrit les données et les étapes
- MLflow trace essais et modèles
- Le quality gate contrôle l’admissibilité

Le MLOps applique la discipline d’ingénierie au cycle de vie du modèle : suivi, reproductibilité, déploiement contrôlé et surveillance. Les outils se complètent plutôt qu’ils ne se remplacent. Transition : détailler DVC.

### 19. DVC versionne les données avec le code

- Git conserve les fichiers de pipeline et les pointeurs
- DVC garde les objets de données dans son cache
- Les hashes relient sorties et entrées
- Les bruts AMMC restent intacts

Git et DVC ont des rôles différents : Git versionne le code et les fichiers de configuration; DVC suit les grands fichiers et leur contenu par empreintes. Les objets eux-mêmes restent dans le cache distant/local configuré. Source : dvc.yaml, dvc.lock et docs/TP_COVERAGE.md.

### 20. Un DAG rend l’exécution rejouable

- Collecte → préparation → entraînement
- AutoML → qualité → test indépendant
- Le cache évite de recalculer les étapes inchangées
- dvc repro : exécution réussie, sans travail à refaire

Le DAG DVC exprime les dépendances entre étapes. Le dernier dvc repro est à jour et le gate a passé ses contrôles; l’absence de recalcul vient du cache et des entrées inchangées. Source : exécution observée de scripts/14_run_full_workflow.ps1 et dvc.lock.

### 21. MLflow Tracking compare les essais

- Runs : paramètres, métriques et artefacts
- Trois expériences FundFlow : régression, classification, risque
- La figure de validation est dérivée des runs
- Les modèles ont des artefacts sérialisés

Un run MLflow est une exécution enregistrée avec son contexte, ses paramètres et ses mesures. Les expériences FundFlow regroupent les essais par tâche. La figure doit être lue comme une comparaison sur validation, pas comme un résultat test. Source : MLflow local et presentation/public/figures/mlflow-validation.json.

### 22. Registry : versionner avant de promouvoir

- Versions candidates enregistrées par tâche
- Alias candidate pour pointer vers la version examinée
- Aucune promotion automatique en production
- Un rollback revient à une version connue

Le Model Registry conserve les versions et métadonnées. Un alias est un nom mobile vers une version. Ici, le flow crée des versions candidates; le quality gate autorise une revue, mais ne publie pas seul en production. Source : reports/quality_gate.json et exécution MLflow du 6 décembre.

### 23. Quality gate : une décision révisable

- Régression meilleure que la persistance
- Classification supérieure au hasard
- Risque comparé à une baseline simple
- Latence, taille et absence de tuning test contrôlées

Le quality gate actuel est passé. Il établit une admissibilité technique à la revue, pas la validité économique ni la calibration du risque. Les seuils de latence et taille sont techniques. Source : reports/quality_gate.json.

### 24. Dépendances et limites restent visibles

- dvc.yaml + dvc.lock décrivent le graphe observé
- params.yaml garde les paramètres du pipeline
- Les objets volumineux ne sont pas tous dans Git
- Un run traçable n’est pas une preuve de valeur métier

Montrer le chemin entre paramètres, entrées, artefacts et métriques. DVC rend l’exécution plus reproductible, sans garantir l’absence d’erreur ni la robustesse économique du modèle. Transition : orchestrer ces étapes avec Prefect.

### 25. Prefect coordonne les tâches du cycle de vie

- Flow : le processus métier complet
- Task : une unité réessayable et observable
- Dépendances : passage des sorties aux étapes suivantes
- Interface : état et chronologie d’exécution

Un flow Prefect représente une orchestration Python et ses tasks. Prefect apporte l’état d’exécution, les logs et la visibilité des tâches. DVC garde le graphe des calculs de données; Prefect orchestre le processus opérationnel plus large. Source : docs/PREFECT_GUIDE.md.

### 26. Le flow FundFlow relie huit étapes

- Collecte et préparation
- Entraînement et quality gate
- Évaluation et explications
- Monitoring et tracking MLflow

Le flow exécuté comprend huit tâches, toutes terminées. Il a démarré à partir des ressources existantes, sans téléchargement de nouvelles publications lorsque le cache suffisait. Mentionner l’identifiant dans les notes du rapport technique, pas nécessairement sur la slide. Source : run Prefect 89ddf250-f9e5-49ad-a7d4-ab5d1ec2b4ac du 6 décembre 2026.

### 27. États et reprises rendent les incidents lisibles

- Chaque tâche expose un état et des logs
- Un échec remonte au flow
- Les retries s’appliquent aux étapes configurées
- Le réentraînement reste soumis au gate

Un état Failed doit arrêter ou faire échouer le flow selon la politique définie. Les retries sont utiles pour les erreurs transitoires, pas pour corriger une donnée invalide. Le déploiement planifié automatique n’est pas configuré.

### 28. Un flow réussi, sans fausse planification

- Exécution observée : Completed
- Huit task runs achevés
- Aucun deployment ou schedule planifié
- Le candidat attend une revue humaine

Présenter exactement l’état du serveur local : exécution réussie à la demande, sans schedule permanent. Ne pas prétendre qu’un worker ou un work pool opère en continu. Cette distinction aide à répondre sur l’automatisation réelle.

### 29. Les explications éclairent, elles ne prouvent pas la causalité

- Global : quelles variables influencent les prédictions ?
- Locale : pourquoi cette observation reçoit ce score ?
- SHAP et LIME répondent à des questions différentes
- La stabilité doit être examinée

L’XAI propose des méthodes pour examiner les comportements d’un modèle. Une contribution n’est pas une cause économique. Introduire SHAP et LIME comme outils d’inspection, avec leurs hypothèses et limites.

### 30. Importance par permutation : lecture globale

- Permuter une variable mesure la perte de performance
- Flux net récent : contribution moyenne la plus élevée
- Performance annuelle et actifs annuels suivent
- L’association n’implique pas causalité

L’importance par permutation est calculée sur la validation chronologique, n=540. La baisse de qualité après permutation indique que le modèle utilise la variable, avec une variabilité mesurée par plusieurs permutations. Source : reports/permutation_importance.json.

### 31. SHAP raconte une prédiction locale

- Observation Actions du 20 novembre 2026
- Prédiction : 0,262 % de ratio de flux
- Référence globale : 0,364 %
- Contributions positives et négatives s’équilibrent

L’explication locale SHAP montre comment les caractéristiques déplacent la sortie depuis une référence vers la prédiction de l’observation Actions. Deux contributions majeures s’annulent presque : performance annuelle et évolution des actifs annuels. Ces valeurs ne décrivent pas un effet causal. Source : reports/shap_local.json.

### 32. LIME est lisible, mais peu fidèle ici

- Surrogate local construit autour d’une observation
- R² de fidélité locale observé : 0,067
- La règle locale varie selon l’échantillonnage
- Ne pas surinterpréter le signe des règles

Le R² local de 0,067 signale que l’approximation LIME représente mal le modèle dans le voisinage choisi. C’est une limite à montrer, pas un résultat à cacher. La stabilité n’est testée que sur un seed dans le rapport actuel. Source : reports/lime_local.json.

### 33. Séparer l’inférence de l’interface

- FastAPI : contrat de prédiction et validation Pydantic
- Django : pages et sessions par rôle
- Docker Compose : services locaux
- Kubernetes : démonstration isolée déjà déployée

Expliquer pourquoi les services ont des responsabilités distinctes. FastAPI sert les opérations ML; Django porte les vues et permissions; Docker Compose lance les services ensemble; Kubernetes démontre orchestration et probes. Source : Docker Compose, manifests k8s et tests observés.

### 34. FastAPI expose un contrat protégé

- /health et /ready pour la santé
- /api/v1/predict protégé par une clé serveur
- Sans clé : HTTP 401
- Aucun secret n’est intégré au client mobile

La clé API doit rester côté serveur. Le smoke test authentifié de l’API a répondu 200; la requête sans clé a répondu 401. Les limites de débit ne sont pas implémentées ou n’ont pas été vérifiées; ne pas les annoncer comme garanties.

### 35. Docker Compose relie quatre services locaux

- API, Web Django et PostgreSQL actifs
- MLflow démarré sur la machine hôte
- Volumes en lecture seule pour les workflows Orange
- Configuration locale dans .env ignoré

Docker Compose a démarré et vérifié l’API, Django et PostgreSQL. MLflow fonctionne sur l’hôte local, hors réseau Compose dans cette configuration. Les clés générées restent dans le fichier ignoré .env. Source : docker-compose.yml et docker compose ps.

### 36. Kubernetes : réplication et health checks

- Cluster kind local, namespace fundflow
- Deployment et Service appliqués
- Deux réplicas prêts au dernier état consigné
- Probes et prédiction authentifiée vérifiées

Le cluster kind est une démonstration locale. L’état précédent enregistré confirme deux réplicas Ready, les probes et la prédiction authentifiée via port-forward. Le déploiement n’est pas une production hautement disponible. Voir docs/KUBERNETES_GUIDE.md et PROGRESS.md.

### 37. Authentification et autorisations par rôle

- Analyste : tableaux de bord financiers
- Administrateur : centre MLOps et workflows Orange
- Contrôle appliqué sur les vues et routes
- Tests directs : accès analyste bloqué, admin autorisé

Les deux tests Django vérifient la route et le téléchargement Orange pour les deux rôles. L’analyste est redirigé vers la connexion pour le centre MLOps; l’administrateur voit les outils. Le mot de passe n’est pas affiché dans la documentation.

### 38. Des interfaces adaptées aux utilisateurs et aux opérateurs

- Dashboard financier responsive
- Centre MLOps réservé à l’administration
- Client React Native Expo
- Données AMMC et scores expérimentaux

La refonte web reprend la densité et la palette sombre du visuel de référence, tout en gardant les sources et avertissements métier. Le mobile utilise React Native avec Expo. La validation mobile sur appareil réel reste ouverte.

### 39. Django sert une vue de marché réelle

- Actifs nets, fonds et flux agrégés publiés
- Historique par catégorie
- Prévisions à la publication suivante prévue
- Score non calibré clairement signalé

Le dashboard demande les données réelles à l’API et n’invente pas de valeurs de démonstration. L’interface indique que les prévisions sont expérimentales, avec dates de publication, modèle et provenance. Une clé est conservée côté serveur.

### 40. Le centre MLOps montre l’état des outils

- Santé API et accès aux interfaces techniques
- Quality gate et période du test
- Workflows Orange téléchargeables par l’admin
- Un service indisponible est signalé comme tel

Le centre n’imite pas MLflow ou Prefect : il expose leur état et leurs accès, et propose les vrais workflows Orange en téléchargement. L’accès est réservé à l’administrateur. Source : web/dashboard/views.py, mlops.html et routes Django.

### 41. Mobile : client Expo prêt à démarrer

- React Native 0.81 et Expo 54
- TypeScript sans erreur à la vérification
- Thèmes clair et sombre définis
- Aucun écran n’a encore été validé sur appareil réel

La vérification TypeScript passe après correction des poids de police. Cela confirme la compilation des types, pas un test d’usage sur téléphone. Le test visuel et la communication API mobile restent à faire sur émulateur ou appareil. Source : mobile/package.json et exécution npx tsc --noEmit.

### 42. Mesurer hors période, puis exposer les limites

- 204 observations du test 2026
- Régression : MAE, RMSE et R²
- Classification : F1 et ROC-AUC
- Risque : F1 faible et PSI à examiner

Les nombres qui suivent viennent de reports/test_metrics.json. Les métriques décrivent les performances sur un holdout chronologique, mais ne garantissent pas un usage futur. Commencer par la tâche de régression.

### 43. La régression progresse, mais explique peu la variance

- FLAML — MAE : 2,904 points de ratio
- RMSE : 5,208 points
- R² : 0,238
- Holdout chronologique : n = 204

MAE est l’erreur absolue moyenne; RMSE pénalise davantage les erreurs importantes; R² résume la part de variance expliquée par rapport à une référence. Le R² reste modeste à 0,238. Le modèle bat la persistance selon le quality gate, mais l’erreur doit être lue avec l’échelle de la cible.

### 44. La direction détecte mieux les cas positifs

- Logistic : F1 0,693
- Précision 0,598 ; rappel 0,823
- ROC-AUC 0,738
- Seuil de classification : 0,5

Précision mesure la part des alertes positives correctes; rappel la part des vrais positifs détectés; F1 équilibre les deux. ROC-AUC mesure le classement à travers les seuils. Le seuil 0,5 est celui du rapport, sans calibration de probabilité.

### 45. Le score de risque exige une prudence renforcée

- Random Forest : F1 0,294
- Précision 0,357 ; rappel 0,250
- Seuil de risque : quantile 0,10 construit sur train
- Score exploratoire, sans recommandation

Le score de risque détecte seulement un quart des cas positifs sur le test et sa précision reste faible. C’est une piste d’exploration, pas une alerte de décision. Le seuil provient du train uniquement pour éviter l’usage du test dans la sélection.

### 46. Monitoring : plusieurs variables dérivent

- PSI sur les déciles du train et les 365 derniers jours
- Actifs nets : PSI 7,732, à examiner
- Nombre de fonds : PSI 8,755, à examiner
- Une dérive demande une analyse, pas un réentraînement automatique

Le Population Stability Index signale un changement de distribution. Ici, des valeurs élevées pour le nombre de fonds, les actifs et l’indice de performance appellent une vérification des changements de périmètre, de normalisation ou de données avant toute décision. Source : reports/monitoring.json.

### 47. Une chaîne réelle, avec des limites explicites

- Collecte AMMC et pipeline reproductible
- Modèles et expériences suivis
- API, Web, rôles et flow exécutés
- Mobile et certaines validations visuelles restent à confirmer

Faire le bilan en distinguant les fonctionnalités réalisées et celles seulement préparées. Le projet a une base technique vérifiable; les métriques de risque, les alertes de dérive et le test mobile imposent encore du travail. Transition : ouvrir sur les perspectives.

### 48. La prochaine étape est une validation métier contrôlée

- Revoir la dérive et la stabilité temporelle
- Valider les prévisions avec un expert métier
- Tester l’app mobile sur Android et iOS
- Ajouter calibration et seuils sous gouvernance

Les perspectives privilégient la qualité de l’évaluation, la calibration et les tests utilisateurs. Toute mise en production devrait nécessiter une validation métier indépendante, une sécurité opérationnelle et une surveillance adaptée. Les modèles n’ont pas d’objectif d’investissement.

### 49. Couverture des onze TP

- TP 1–4 : suivi, pipeline, service, versionnement
- TP 5–6 : AutoML, low-code et évaluation
- TP 7–8 : Prefect et explicabilité
- TP 9–11 : déploiement, API, Web et mobile

La matrice d’annexe détaille les pages, livrables et états vérifiables. Les adaptations suivent le projet AMMC au lieu de reprendre des jeux d’exemple synthétiques du support. Certaines exigences du TP restent partiellement démontrées, notamment l’usage mobile physique.

### 50. Merci pour votre attention

- Rafik Mohamed Khalil · Ilias Farah
- FundFlow AI · Soutenance MLOps 2026–2027

Remercier le jury et inviter aux questions. Répondre à partir des preuves consignées dans les rapports et signaler explicitement toute limite. Source : ensemble du dépôt FundFlow AI.

### 51. Glossaire technique essentiel

- DVC : suivi des données et pipelines par empreintes
- MLflow : tracking et registre des modèles
- Prefect : orchestration des flows et tasks
- FLAML : recherche AutoML à budget borné
- SHAP/LIME : explications locales ou globales

Utiliser ce glossaire pour définir les outils sans les confondre. DVC ne planifie pas les tâches à lui seul; Prefect ne versionne pas les fichiers; MLflow suit les essais et versions; FLAML explore les modèles.

### 52. Glossaire métier et métriques

- OPCVM : organisme de placement collectif en valeurs mobilières
- MAE / RMSE : tailles d’erreur de régression
- R² : variance expliquée relative
- Précision / rappel / F1 : compromis de classification
- PSI : indicateur de déplacement de distribution

Définir l’unité des erreurs avant de comparer les modèles. Le PSI est un indicateur exploratoire dont l’interprétation dépend des classes, des bins et du périmètre. Sources : reports/test_metrics.json, reports/monitoring.json.

### 53. Questions du jury — choix des outils

- Pourquoi DVC avec Git ? — données et code n’ont pas le même stockage
- DVC ou Prefect ? — versionnement/reproducibilité vs orchestration
- MLflow ou FLAML ? — suivi/registre vs recherche de modèles
- Pourquoi Orange ? — rendre visible le workflow low-code

Répondre par le rôle précis dans le projet et citer une preuve locale. Les outils ne sont pas interchangeables. Rappeler que les workflows Orange utilisent les tables générées depuis le vrai dataset AMMC.

### 54. Questions du jury — données et modèle

- Comment éviter le leakage ? — ordre temporel et features retardées
- Pourquoi une séparation temporelle ? — simuler le futur
- Pourquoi SHAP et LIME ? — angles d’explication différents
- Le modèle prouve-t-il une causalité ? — non

Décrire le holdout 2026 et le fait que le test n’a servi ni au choix ni au tuning. SHAP distribue des contributions selon une référence; LIME ajuste un modèle local. Aucune méthode ne prouve la causalité.

### 55. Questions du jury — exploitation

- Docker / Kubernetes ? — conteneuriser vs orchestrer des pods
- Prefect / Kubernetes ? — DAG applicatif vs infrastructure
- FastAPI et Django ? — API ML vs interface web/permissions
- Comment automatiser le réentraînement ? — flow + gate + revue

Préciser que le déploiement kind local est une démonstration, et que les workflows Prefect ont été exécutés manuellement sans schedule permanent. L’automatisation de production n’est pas configurée.

### 56. Questions du jury — sécurité et surveillance

- Comment sécuriser l’API ? — clé serveur et validation de requête
- JWT ? — non utilisé dans le parcours observé
- Comment détecter le drift ? — PSI sur une fenêtre récente
- Que faire avant réentraînement ? — vérifier source, qualité et contexte

L’accès API est contrôlé par une clé conservée côté serveur; Django distingue analyste et administrateur. Les limites de débit n’ont pas été vérifiées. La dérive doit être interprétée avant de déclencher un réentraînement.

### 57. Matrice des TP 1 à 6

- TP1 p.1–6 : MLflow, expériences et artefacts · exécuté
- TP2 p.7–14 : collecte, contrôles, pipeline DVC · passé
- TP3 p.15–19 : modèles, registry, FastAPI · validé
- TP4 p.20–24 : données/pipeline versionnés · repro/push
- TP5–6 p.25–43 : FLAML et cinq workflows Orange exécutés

Le support de 127 pages est mis en correspondance avec les preuves du dépôt. Orange a exécuté cinq workflows natifs sur les entrées AMMC, avec validation chronologique. Source : docs/TP_COVERAGE.md et reports/orange_execution.json.

### 58. Matrice des TP 7 à 11

- TP7 p.44–51 : Prefect · flow exécuté, pas de schedule
- TP8 p.52–66 : XAI · SHAP/LIME/permutation produits
- TP9 p.67–80 : Docker/Kubernetes · démonstration kind consignée
- TP10 p.81–101 : API sécurisée · health, 401 et 200
- TP11 p.102–127 : interfaces · Web validé, mobile TypeScript

Consulter docs/TP_COVERAGE.md et PROGRESS.md pour les réserves à jour. La vérification TypeScript mobile ne remplace pas un test sur appareil. Le build Docker/Kubernetes décrit dans le guide est bien distinct d’un déploiement de production.

### 59. Reproductibilité et commandes de lancement

- docker compose up -d api web postgres
- py -3.12 -m mlflow server — port 5001
- .\scripts\14_run_full_workflow.ps1
- cd mobile; npm run start
- Détails et prérequis : README.md et docs/

Adapter les commandes à PowerShell : appeler le script .ps1 directement; la commande Prefect du guide est séparée de Docker Compose. Les secrets restent dans .env et ne doivent pas être copiés dans une présentation ou un client mobile. Les ports actuels sont API 8000, Web 8001, MLflow 5001 et Prefect 4200.

### 60. Sources, limites et gouvernance

- AMMC sur data.gov.ma : source métier
- MLOps_TP_01_a_11.pdf : référence pédagogique
- TEST_REPORT.md et reports/*.json : métriques
- AGENTS.md : règles de données et usage
- Toute alerte est expérimentale, jamais un conseil

Présenter les sources internes, les dates et les limites du projet. Ne pas extrapoler les métriques à l’ensemble du marché sans étude. Les publications brutes sont suivies par SHA-256; les scores et alertes ne sont pas des recommandations. Source : AGENTS.md, docs/TP_COVERAGE.md et rapports.

## Questions probables du jury et réponses

### Pourquoi utiliser DVC avec Git ?
Git versionne le code et les configurations textuelles; DVC suit les grands fichiers de données et les sorties par empreintes, sans gonfler l’historique Git.

### Quelle différence entre DVC et Prefect ?
DVC relie les fichiers, paramètres, sorties et dépendances d’un pipeline reproductible. Prefect orchestre un processus Python, ses états, ses tâches et ses reprises.

### Quelle différence entre MLflow et FLAML ?
FLAML explore des configurations de modèles avec un budget. MLflow enregistre les essais, artefacts, métriques et versions candidates.

### Pourquoi utiliser Orange ?
Orange donne une représentation low-code en widgets pour inspecter données et enchaînements. Il complète les scripts reproductibles; il ne les remplace pas.

### Pourquoi SHAP et LIME ? Quelle différence ?
SHAP répartit la différence entre une référence et une prédiction selon des valeurs de Shapley. LIME ajuste un substitut local dans le voisinage d’un cas. Les deux expliquent le comportement du modèle, sans démontrer une cause; ici, LIME a une fidélité faible.

### Pourquoi Kubernetes ? Quelle différence avec Docker ?
Docker construit et exécute des conteneurs. Kubernetes orchestre des pods, réplications, services et probes. Le cluster FundFlow est une démonstration locale kind, pas une production.

### Quelle différence entre Prefect et Kubernetes ?
Prefect orchestre les étapes métier du pipeline; Kubernetes gère l’exécution et la disponibilité des conteneurs à l’échelle du cluster.

### Pourquoi FastAPI et Django ensemble ?
FastAPI expose le contrat d’inférence et ses contrôles d’entrée. Django gère les pages web, les sessions et les permissions analyste/admin.

### Comment le modèle est-il versionné ?
Les runs et artefacts sont tracés dans MLflow; les modèles retenus ont des versions candidates et l’alias candidate. La promotion en production reste humaine.

### Comment éviter le Data Leakage ?
Les variables proviennent de l’observation et de son historique passé. Les données sont séparées dans l’ordre chronologique; 2026 reste un holdout indépendant sans réglage.

### Comment automatiser le réentraînement ?
Le flow Prefect relie collecte, préparation, entraînement, gate, évaluation et tracking. Une planification permanente et une promotion automatique ne sont pas configurées; il faut d’abord une revue humaine.

### Comment sécuriser l’application ?
La clé API est côté serveur; l’API renvoie 401 sans clé; Django protège les routes MLOps par rôle. Les tests confirment analyste bloqué et administrateur autorisé. Rate limiting et HTTPS de production restent à traiter.

### Comment détecter le Data Drift ?
Le rapport calcule le PSI entre le train et les 365 derniers jours. Les valeurs élevées sont des signaux à diagnostiquer avant de modifier ou réentraîner le modèle.

### Pourquoi une séparation temporelle ?
Une validation aléatoire mélangerait le passé et le futur et donnerait un test moins représentatif de l’usage sur une future publication.

### Le modèle fournit-il une recommandation d’investissement ?
Non. Les sorties sont expérimentales, les probabilités ne sont pas calibrées et les scores signalent seulement des éléments à examiner.

## Sources de référence

- AMMC, publications OPCVM diffusées sur data.gov.ma; manifeste avec empreintes SHA-256.
- `reports/test_metrics.json`, `reports/quality_gate.json`, `reports/monitoring.json`.
- `reports/permutation_importance.json`, `reports/shap_local.json`, `reports/lime_local.json`.
- `docs/TP_COVERAGE.md`, `docs/TEST_REPORT.md`, `PROGRESS.md`.
- Support pédagogique `MLOps_TP_01_a_11.pdf` (127 pages).
