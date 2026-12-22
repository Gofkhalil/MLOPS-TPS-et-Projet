# FundFlow AI — règles du dépôt

- Projet indépendant, sans référence au dépôt Big Data voisin.
- Source métier unique : publications OPCVM de l'AMMC sur data.gov.ma.
- Ne jamais fabriquer données, métriques, captures ou preuves.
- Données brutes immuables, provenance et SHA-256 obligatoires.
- Aucune fuite temporelle : cible au prochain jour de publication exact.
- Séparation chronologique; le test reste isolé.
- Les catégories sont des groupes financiers, pas démographiques.
- Les alertes et scores sont expérimentaux, jamais des recommandations.
- Ne pas utiliser Spark, Kafka, Delta Lake, Databricks, Hadoop, Airflow, Streamlit, KNIME, H2O, Flask, Flutter ou Node-RED.
- Avant d'annoncer un livrable, le lancer ou vérifier son comportement et consigner le résultat dans PROGRESS.md.
- Figer seulement les versions effectivement vérifiées. Python ciblé : 3.12; Python 3.13 présent sur la machine au démarrage.
