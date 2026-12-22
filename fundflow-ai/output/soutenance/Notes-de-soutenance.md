# FundFlow AI — Notes de la soutenance finale

## 1. FundFlow AI

Présenter le cas des OPCVM marocains. L’enjeu est de vérifier la chaîne depuis une publication jusqu’à une prévision expérimentale. La vignette de couverture est conceptuelle.

## 2. Du marché à la démonstration

Le jury verra la source, la méthode de sélection et une inférence réelle avant les résultats de test.

## 3. Comprendre le marché et son calendrier

Poser le vocabulaire avant les métriques et rappeler que les agrégats représentent des catégories financières.

## 4. Les actifs nets et les flux mesurent deux choses

Une hausse des actifs nets peut venir de la performance autant que du flux. Le projet ne déduit donc pas les souscriptions de la variation du stock.

## 5. 560 ressources officielles alimentent le projet

Les chiffres viennent de data/reference/download_manifest.json et orange/data/manifest.json. Les ressources restent immuables et sont identifiées par SHA-256.

## 6. Chaque observation garde son origine

Faire le lien entre les classeurs bruts, la table canonique et ses dérivés. Les lignes incomplètes restent identifiées et le pipeline traite les valeurs manquantes.

## 7. La cible existe seulement si J+7 a été publié

Aucune interpolation et aucune substitution par la prochaine date disponible si t+7 manque. Source : fundflow/data/features.py, build_exact_horizon_labels.

## 8. La séparation temporelle protège le test

La date d’observation et la date cible appartiennent à la partition utilisée lorsqu’on mesure le test. Les informations futures ne construisent pas les variables.

## 9. Estimer le flux et qualifier le signal

Expliquer la différence entre un montant de régression, une classe et un score exploratoire.

## 10. Trois sorties répondent à trois questions

Le seuil de risque dépend d’un quantile calculé sur le train par catégorie. Les scores ne sont pas calibrés et les modèles peuvent donner des signaux différents.

## 11. FLAML explore les modèles sous une limite de temps

FLAML explore les configurations dans le budget fixé. La sélection reste chronologique et la mesure du test 2026 est distincte. Source : reports/quality_gate.json.

## 12. Orange ouvre la validation dans un workflow graphique

Le widget utilise les tables préparées AMMC. Les cinq workflows natifs se sont exécutés. Les scores affichés relèvent de la validation, pas du holdout 2026. Source : reports/orange_execution.json.

## 13. Relier les calculs, les versions et les exécutions

Expliquer les rôles distincts des outils avant d’ouvrir les preuves d’exécution.

## 14. Le DAG rend les dépendances explicites

DAG issu de dvc dag --dot. Git conserve le code et DVC déclare les entrées, commandes et sorties. Le statut actuel signale des sorties modifiées après la réexécution Prefect.

## 15. Le verrou identifie un état précis des données

Le pipeline complet a déjà été exécuté. Le dvc status de cette session détecte des modifications de sorties et dépendances. Ne pas annoncer un cache entièrement à jour.

## 16. Les expériences sont rangées par tâche

La capture a été prise sur le serveur MLflow du projet. Un run est une exécution documentée. Le registre suit séparément les versions candidates.

## 17. Le registre prépare une décision de promotion

Le gate contrôle l’admissibilité technique. Le déploiement local présente un résultat expérimental et le projet ne promeut pas automatiquement en production.

## 18. Prefect a exécuté les huit tâches du cycle

Run 89ddf250-f9e5-49ad-a7d4-ab5d1ec2b4ac. Montrer la chronologie collecte, préparation, entraînement, gate, évaluation, explication, monitoring et tracking.

## 19. Un statut d’exécution et une date servent à l’audit

Un flow relie des tâches Python, un déploiement définit comment lancer un flow et un worker exécute les travaux planifiés. Ici, l’exécution à la demande est la preuve disponible.

## 20. Expliquer une prédiction identifiable

Le projet fournit des contributions locales pour la régression. Elles expliquent le comportement du modèle, pas les causes économiques.

## 21. SHAP et LIME éclairent une même sortie différemment

Le référentiel vient du train, avant la date d’observation. Une valeur manquante peut rendre LIME indisponible. Ne pas généraliser un résultat local à toutes les catégories.

## 22. Le Lab calcule les contributions SHAP à la demande

Capture de la demande Actions du 20 novembre. L’explication est produite avec le modèle de la requête et un échantillon de référence d’entraînement. Source : endpoint lab/predict.

## 23. Rendre le calcul testable en direct

Passer des outils d’ingénierie aux interfaces, en rappelant que la clé d’inférence reste côté serveur.

## 24. La demande traverse quatre frontières

Le rôle staff protège l’administration. Les historiques sont personnels. Le client Expo emploie un code temporaire et le serveur appelle FastAPI avec la clé API.

## 25. Compose et Kubernetes ont des rôles distincts

La démonstration Kubernetes vérifie le déploiement API existant avec kubectl. La version de démonstration du Lab a été vérifiée séparément. Ne pas présenter le cluster local comme une production.

## 26. Le tableau de marché met les chiffres clés en premier

Montrer le total observé à la dernière date et rappeler que l’allocation vient des catégories de la publication. Le sélecteur modifie le nombre de points réellement affichés.

## 27. La supervision rapproche santé et qualité

La console ne présente pas un historique simulé de performance. Les états affichés sont mesurés au chargement et les métriques viennent des rapports.

## 28. Une observation publiée déclenche une inférence

Exécuter Actions au 20 novembre 2026 devant le jury. La régression et la direction possèdent des objectifs distincts. La capture décrit une exécution réelle.

## 29. Le scénario mesure l’effet d’une modification

Le scénario de démonstration remplace les souscriptions par 5 milliards de MAD. L’écart est calculé entre deux sorties réelles du modèle. La modification ne touche jamais la table AMMC.

## 30. Le backtest confronte les prédictions au réalisé

Le résultat de la fenêtre Actions ne représente pas la performance de tout le test 2026. Le R² négatif signale une faible généralisation sur cette catégorie. Source : capture et réponse du backtest.

## 31. Les tests sont vérifiables et rejouables

Le scénario import CSV a été exécuté du contrôle au rejeu. Les extensions, les lignes, les champs et les formules sont contrôlés. Les tests restent attachés au compte.

## 32. Chaque compte retrouve ses propres tests

L’isolation a été testée en demandant l’export et le rejeu depuis un autre compte. Le serveur a répondu 404 dans les deux cas.

## 33. La prédiction fonctionne dans la vue mobile Expo

Les captures proviennent du client React Native compilé pour le Web, à 390 px. L’inférence a traversé le code temporaire, Django et FastAPI. Le parcours iOS physique reste à vérifier.

## 34. Présenter les résultats avec leurs limites

Présenter le holdout 2026 complet, après avoir montré le backtest d’une seule catégorie.

## 35. La régression explique une part modeste de la variance

Résultats sur l’ensemble du test indépendant de 204 lignes, issus de reports/test_metrics.json. Comparer avec le backtest Actions uniquement si on précise les périmètres.

## 36. La détection de risque manque encore des événements

La mesure de risque ne suffit pas à une alerte décisionnelle. Les probabilités ne sont pas calibrées. Source : reports/test_metrics.json.

## 37. Le PSI déclenche une investigation

Le PSI est un indicateur de déplacement et pas une métrique de précision. Le rapport marque les variables au-dessus du seuil exploratoire de 0,2. Source : reports/monitoring.json.

## 38. Les vérifications couvrent les parcours à démontrer

Le parcours Expo a été vérifié via navigateur et API locale. L’installation native iOS n’est pas validée. Les commandes sont consignées dans PROGRESS.md.

## 39. Les prochaines validations portent sur le risque et l’exploitation

Le serveur est une démo locale. Les résultats ne sont pas des recommandations. La version d’Expo Go du téléphone a signalé une incompatibilité et Safari est disponible pour la démonstration.

## 40. Un parcours de soutenance en quatre actions

Scénario de secours : ouvrir les captures réelles de l’exécution si un service ne répond pas et identifier clairement qu’il s’agit d’une preuve enregistrée.

## 41. Merci pour votre attention

Revenir à la chaîne complète : traçabilité de la source, validation chronologique et prévision expérimentale. Inviter aux questions.

## 42. Couverture des TP 1 à 6

Matrice détaillée : docs/TP_COVERAGE.md, avec correspondance des pages et preuves. TP 5 Orange est désormais exécuté avec les widgets natifs.

## 43. Couverture des TP 7 à 11

Le cluster local possède deux réplicas prêts. Le client Expo fonctionne dans le navigateur et l’essai iOS natif reste à faire.

## 44. Les termes essentiels pour le jury

Citer les référentiels précis des mesures et distinguer validation et test. Les définitions complètes sont dans les notes de soutenance.

## 45. Questions pour expliquer les choix du projet

Expliquer les limites avant d’argumenter une possible suite métier. Le support oral détaillé fournit des questions supplémentaires.
