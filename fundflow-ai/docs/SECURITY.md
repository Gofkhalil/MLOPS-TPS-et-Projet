# Sécurité

L'API de prédiction refuse les requêtes si `FUNDFLOW_API_KEY` n'est pas configurée (503), puis compare `X-API-Key` en temps constant (401 si invalide). Les autres endpoints de lecture ne transmettent pas de secret. Les entrées Pydantic interdisent les champs supplémentaires; les dates/catégories inexistantes échouent explicitement. Django utilise le middleware CSRF/session natif; son tableau de bord est protégé par authentification.

En local, stocker les clés dans `.env` (ignoré Git), jamais dans le client Expo. TLS, rotation de clés, RBAC analyste/admin, rate limit distribué, audit centralisé et gestionnaire externe de secrets ne sont pas encore terminés. Ne pas exposer ce prototype au réseau public avant mise en place de ces protections.
