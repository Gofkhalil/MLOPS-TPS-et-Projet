# Jeu de données AMMC

Source primaire : portail Open Data du Maroc, organisation AMMC; API CKAN publique. Identifiants annuels interrogés : `stat-hebdo-opcvm-2016` à `stat-hebdo-opcvm-2026`. Chaque ressource est liée au paquet CKAN, au nom, à l'URL, au SHA-256 et à sa date de récupération. Le portail peut ajouter ou remplacer des ressources : la collecte relit les métadonnées à chaque exécution.

Les fichiers utilisent des structures Excel historiques et contiennent plusieurs blocs de tables. Un échantillon réel 2026 révèle (1) actif net, nombre d'OPCVM, structure et variations par catégorie, (2) indices de performance, (3) actifs par catégorie de valeurs et (4) souscriptions/rachats en tableau pivot. Le collecteur retient les fichiers `.xls` et `.xlsx`; le parseur refuse les structures inconnues sans supprimer l'original.

Montants issus des champs « Montant » et des souscriptions/rachats : dirhams (MAD) selon les fichiers observés. Les transformations et hypothèses devront être revalidées selon année. Les catégories pouvant être absentes d'une période sont conservées comme absence, jamais converties implicitement en zéro.

Licence indiquée par CKAN : ODbL. Conserver attribution AMMC / data.gov.ma, métadonnées de licence et provenance de la base dérivée; vérifier les obligations de partage à l'identique pour toute redistribution.
