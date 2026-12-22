# Limites connues

- Les données sont agrégées au niveau catégorie; elles ne décrivent ni un fonds individuellement ni les investisseurs.
- Les historiques du portail contiennent des tableaux légèrement différents et 42 doublons date-catégorie; la canonicalisation conserve la version dont les métadonnées `last_modified` sont les plus récentes, avec une règle de départage par récupération puis hash. Les variantes restent archivées dans l'interim et le manifeste.
- Les valeurs d'indice de performance manquent pour 553 lignes et les flux manquent sur six cellules; NA est conservé et imputé seulement à l'intérieur du pipeline modèle.
- L'évaluation 2026 est temporelle et indépendante du choix sur validation, mais pas une étude prospective postérieure au sujet du projet.
- Le R² test de la régression est légèrement négatif; le détecteur de sorties exceptionnelles n'a qu'un rappel de 0,25 au seuil par défaut. Aucun modèle n'est certifié ni automatiquement promu en production.
- Les scores de classification sont non calibrés. Une absence d'alerte ne signifie pas absence de risque.
- Le service local stocke les artefacts et prévisions sur disque/SQLite; PostgreSQL, logs d'audit durables, RBAC complet, rate limiting distribué, Mobile et déploiement Kubernetes doivent encore être démontrés.
