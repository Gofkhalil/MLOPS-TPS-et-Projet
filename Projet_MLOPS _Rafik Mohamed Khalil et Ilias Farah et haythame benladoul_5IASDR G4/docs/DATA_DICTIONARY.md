# Dictionnaire harmonisé (cible)

| Colonne | Type | Définition / unité | Origine |
|---|---|---|---|
| `date` | date | Date publiée, lue du nom de ressource | fichier AMMC |
| `category` | texte | Catégorie OPCVM harmonisée; six libellés ciblés | tableau des actifs |
| `fund_count` | entier | Nombre d'OPCVM dans la catégorie | tableau des actifs |
| `net_assets_mad` | MAD | Actif net de catégorie | tableau des actifs |
| `market_share_pct` | % | Structure publiée | tableau des actifs |
| `asset_weekly_pct`, `asset_monthly_pct`, `asset_annual_pct` | % | Variations publiées de l'actif net | tableau des actifs |
| `performance_index` | indice | Niveau d'indice de performance | bloc indices |
| `performance_*_pct` | % | Variations publiées de l'indice | bloc indices |
| `subscriptions_mad`, `redemptions_mad` | MAD | Volumes de souscriptions/rachats | bloc flux pivoté |
| `source_year`, `source_file`, `source_url`, `source_sha256`, `source_sheet`, `retrieved_at` | provenance | Audit de la publication source | CKAN/collecteur |

Certaines colonnes peuvent manquer dans des versions historiques. Une absence de table n'est pas un montant nul. Les champs et la couverture temporelle finaux doivent être mis à jour après passage de la collecte complète.
