# Contrat API v1

| Méthode | Route | Auth | Description |
|---|---|---|---|
| GET | `/health` | publique | processus vivant |
| GET | `/ready` | publique | dataset préparé présent |
| GET | `/api/v1/categories` | publique | catégories observées |
| GET | `/api/v1/market/overview` | publique | dernière publication et agrégats par catégorie |
| GET | `/api/v1/market/history?category=...&limit=80` | publique | série publiée, limite 1–2000 |
| POST | `/api/v1/predict` | `X-API-Key` côté serveur | entrée `{date, category}`; 503 sans secret/modèle, 404 si la publication n'existe pas |

Exemple : `{ "date": "2026-11-20", "category": "Actions" }`. La réponse porte identifiant de requête, publication, cible date+7, ratio et montant MAD, sens, scores non calibrés, empreinte modèle, hash source et latence. Swagger `/docs`. Les autres endpoints de registre/admin décrits au cahier des charges ne sont pas encore implémentés.
