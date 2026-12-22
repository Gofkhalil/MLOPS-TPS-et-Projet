# MLOps • FundFlow AI et travaux pratiques

**EMSI · 5IASDR G4**

[Projet](fundflow-ai/) · [Architecture](fundflow-ai/docs/ARCHITECTURE.md) · [Soutenance PDF](fundflow-ai/output/pdf/FundFlow-AI-Soutenance.pdf) · [Présentation interactive](fundflow-ai/livrables/) · [Travaux pratiques](tp-mlops/)

## 01 — FundFlow AI

**Rafik Mohamed Khalil · Ilias Farah · Haythame Benladoul**

À partir des publications de l’AMMC, FundFlow AI estime les flux nets des OPCVM marocains à sept jours et repère les risques de sortie de capitaux. Les prévisions sont expérimentales et ne constituent pas des conseils financiers.

![Architecture de FundFlow AI](fundflow-ai/docs/Architecture_globale_FundFlow_AI.png)

| Étape | Ressources |
| --- | --- |
| Comprendre les données | [Sources](fundflow-ai/docs/DATASET.md) · [Variables](fundflow-ai/docs/FEATURE_ENGINEERING.md) |
| Reproduire les traitements | [Pipeline DVC](fundflow-ai/dvc.yaml) · [Paramètres](fundflow-ai/params.yaml) |
| Évaluer les modèles | [Comparaison AutoML](fundflow-ai/docs/AUTOML_COMPARISON.md) · [Audit des prévisions](fundflow-ai/output/audit_predictions/AUDIT.md) |
| Déployer et tester | [Docker](fundflow-ai/docs/DOCKER_GUIDE.md) · [API](fundflow-ai/docs/API_CONTRACT.md) · [Tests](fundflow-ai/tests/) |

Pour une visite guidée, consulter la [documentation technique](fundflow-ai/output/pdf/Documentation_Technique_Detaillee_FundFlow_AI.pdf). Pour visionner la présentation interactive, télécharger le fichier HTML et l’ouvrir dans un navigateur.

### Résultats sur les données de test

Les trois modèles ont été évalués sur 204 observations à partir de 2026. La sélection des modèles a eu lieu sur la période de validation, avant le test chronologique.

| Question à J+7 | Modèle retenu | Résultat |
| --- | --- | --- |
| Quel sera le ratio de flux net ? | Régression sélectionnée par FLAML | Erreur absolue moyenne de 2,90 points de pourcentage |
| Les sorties dépasseront-elles les entrées ? | Régression logistique | F1 de 0,693 et rappel de 82,3 % |
| La sortie sera-t-elle exceptionnelle ? | Forêt aléatoire | F1 de 0,294 et rappel de 25 % |

Au seuil de 0,5, la forêt aléatoire ne repère qu’une sortie exceptionnelle sur quatre. Cette limite est importante pour interpréter les alertes.

[Mesures du test](fundflow-ai/reports/test_metrics.json) · [Critères de sélection](fundflow-ai/reports/quality_gate.json)

## 02 — Travaux pratiques

**Rafik Mohamed Khalil** · Détection de fraude sur des transactions synthétiques

| Parcours | Accès direct |
| --- | --- |
| Génération, entraînement et suivi MLflow | [Données](tp-mlops/donnees.py) · [Code Python](tp-mlops/src/) · [Pipeline DVC](tp-mlops/dvc.yaml) |
| Automatisation et interprétation | [Orange](tp-mlops/workflows/) · [Prefect](tp-mlops/flow_mlops.py) · [Fiche du modèle](tp-mlops/MODEL_CARD.md) |
| Mise en production | [API](tp-mlops/fraude-api/) · [Kubernetes](tp-mlops/k8s/) |
| Applications | [TP 10 — FastAPI et tests](tp-mlops/tp10-api/) · [TP 11 — Web et mobile](tp-mlops/tp11-projet/) |

Le [rapport de classification](tp-mlops/reports/metrics.json) indique un score F1 de **0,864** sur les transactions synthétiques. La [matrice de confusion](tp-mlops/reports/confusion.png) détaille les erreurs et le [graphique SHAP](tp-mlops/reports/shap_global.png) montre les variables qui influencent les prédictions.

## Exécution locale

Suivre le [guide FundFlow AI](fundflow-ai/README.md) depuis `fundflow-ai` ou le [guide des TP](tp-mlops/README.md) depuis la racine du dépôt. Chaque volet possède ses propres dépendances et son propre pipeline DVC.

Les secrets, certificats, caches DVC, bases MLflow et modèles sérialisés locaux restent hors du dépôt. Le stockage DVC de FundFlow est local à la machine d’origine. Sur une autre machine, restaurer les artefacts depuis une source accessible ou les régénérer avant de lancer les services qui en dépendent.
