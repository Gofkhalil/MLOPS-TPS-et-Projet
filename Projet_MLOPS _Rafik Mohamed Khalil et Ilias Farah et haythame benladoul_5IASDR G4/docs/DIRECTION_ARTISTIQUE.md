# Direction artistique FundFlow AI

## Ouvrir la démo

Depuis le PC qui exécute le projet, ouvrir [le marché OPCVM](http://localhost:8001/preview/) puis se connecter avec le compte analyste local. La navigation ouvre le [Prediction Lab](http://localhost:8001/preview/lab/) et [l’aperçu mobile](http://localhost:8001/preview/mobile/). Le compte administrateur accède aussi à la [supervision MLOps](http://localhost:8001/preview/ops/).

Le lab pilote permet de choisir une catégorie et une date AMMC puis d’appeler FastAPI. « Résultat à afficher » contrôle les résultats visibles. FastAPI exécute actuellement la régression, la classification et le score de risque en un seul appel. La clé reste côté serveur.

L’aperçu mobile est servi par le Web pour la validation visuelle. Le test de l’interface native et les autres modes du laboratoire relèvent de la refonte après validation.

## Direction proposée

| Écran | Principes |
|---|---|
| Marché | Bleu nuit et turquoise. Les données financières occupent le premier plan, avec une courbe interactive et la composition du marché. |
| Supervision | Violet pour les mesures du modèle et vert pour l’état des services. Le test 2026, la dérive et la santé HTTP sont visibles ensemble. |
| Prediction Lab | Paramètres à gauche, résultats à droite et trace de l’appel. Le résultat s’affiche avant le formulaire sur mobile après une prédiction. |
| Mobile | Trois actions principales, chiffres compacts et cartes empilées. |
| Soutenance | Fonds clairs pour les explications et les captures. Un fond bleu nuit distingue la page d’architecture. |

## Captures issues de l’exécution

Les dossiers `output/direction/` contiennent les captures `marche.png`, `admin.png`, `lab.png`, `mobile.png` et `mobile-lab.png`. Le scénario du Lab utilise Actions au 20 novembre 2026. Les métriques du test proviennent de `reports/test_metrics.json`, la dérive de `reports/monitoring.json`, et la courbe de l’API de marché.
