# MLOps • FundFlow AI et travaux pratiques

**EMSI · 5IASDR G4**

[Projet](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/) · [Architecture](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/docs/ARCHITECTURE.md) · [Soutenance PDF](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/output/pdf/FundFlow-AI-Soutenance.pdf) · [Présentation interactive](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/livrables/) · [Travaux pratiques](TPS_MLOPS/)

## 01 — FundFlow AI

**Rafik Mohamed Khalil · Ilias Farah · Haythame Benladoul**

À partir des publications de l’AMMC, FundFlow AI estime les flux nets des OPCVM marocains à sept jours et repère les risques de sortie de capitaux. Les prévisions sont expérimentales et ne constituent pas des conseils financiers.

![Architecture de FundFlow AI](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/docs/Architecture_globale_FundFlow_AI.png)

| Étape | Ressources |
| --- | --- |
| Comprendre les données | [Sources](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/docs/DATASET.md) · [Variables](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/docs/FEATURE_ENGINEERING.md) |
| Reproduire les traitements | [Pipeline DVC](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/dvc.yaml) · [Paramètres](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/params.yaml) |
| Évaluer les modèles | [Comparaison AutoML](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/docs/AUTOML_COMPARISON.md) · [Audit des prévisions](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/output/audit_predictions/AUDIT.md) |
| Déployer et tester | [Docker](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/docs/DOCKER_GUIDE.md) · [API](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/docs/API_CONTRACT.md) · [Tests](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/tests/) |

Pour une visite guidée, consulter la [documentation technique](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/output/pdf/Documentation_Technique_Detaillee_FundFlow_AI.pdf). Pour visionner la présentation interactive, télécharger le fichier HTML et l’ouvrir dans un navigateur.

### Résultats sur les données de test

Les trois modèles ont été évalués sur 204 observations à partir de 2026. La sélection des modèles a eu lieu sur la période de validation, avant le test chronologique.

| Question à J+7 | Modèle retenu | Résultat |
| --- | --- | --- |
| Quel sera le ratio de flux net ? | Régression sélectionnée par FLAML | Erreur absolue moyenne de 2,90 points de pourcentage |
| Les sorties dépasseront-elles les entrées ? | Régression logistique | F1 de 0,693 et rappel de 82,3 % |
| La sortie sera-t-elle exceptionnelle ? | Forêt aléatoire | F1 de 0,294 et rappel de 25 % |

Au seuil de 0,5, la forêt aléatoire ne repère qu’une sortie exceptionnelle sur quatre. Cette limite est importante pour interpréter les alertes.

[Mesures du test](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/reports/test_metrics.json) · [Critères de sélection](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/reports/quality_gate.json)

## 02 — Travaux pratiques

**Rafik Mohamed Khalil** · Détection de fraude sur des transactions synthétiques

| Parcours | Accès direct |
| --- | --- |
| Génération, entraînement et suivi MLflow | [Données](TPS_MLOPS/donnees.py) · [Code Python](TPS_MLOPS/src/) · [Pipeline DVC](TPS_MLOPS/dvc.yaml) |
| Automatisation et interprétation | [Orange](TPS_MLOPS/workflows/) · [Prefect](TPS_MLOPS/flow_mlops.py) · [Fiche du modèle](TPS_MLOPS/MODEL_CARD.md) |
| Mise en production | [API](TPS_MLOPS/fraude-api/) · [Kubernetes](TPS_MLOPS/k8s/) |
| Applications | [TP 10 — FastAPI et tests](TPS_MLOPS/tp10-api/) · [TP 11 — Web et mobile](TPS_MLOPS/tp11-projet/) |

Le [rapport de classification](TPS_MLOPS/reports/metrics.json) indique un score F1 de **0,864** sur les transactions synthétiques. La [matrice de confusion](TPS_MLOPS/reports/confusion.png) détaille les erreurs et le [graphique SHAP](TPS_MLOPS/reports/shap_global.png) montre les variables qui influencent les prédictions.

## Exécution locale

Suivre le [guide FundFlow AI](Projet_MLOPS%20_Rafik%20Mohamed%20Khalil%20et%20Ilias%20Farah%20et%20haythame%20benladoul_5IASDR%20G4/README.md) depuis `Projet_MLOPS _Rafik Mohamed Khalil et Ilias Farah et haythame benladoul_5IASDR G4` ou le [guide des TP](TPS_MLOPS/README.md) depuis la racine du dépôt. Chaque volet possède ses propres dépendances et son propre pipeline DVC.

Les secrets, certificats, caches DVC, bases MLflow et modèles sérialisés locaux restent hors du dépôt. Le stockage DVC de FundFlow est local à la machine d’origine. Sur une autre machine, restaurer les artefacts depuis une source accessible ou les régénérer avant de lancer les services qui en dépendent.
