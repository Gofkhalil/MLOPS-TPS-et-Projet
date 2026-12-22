# Mobile Expo

`mobile/` contient le client Expo TypeScript. Son écran de marché appelle l'endpoint public d'overview; l'URL se configure avec `EXPO_PUBLIC_API_URL` dans `mobile/.env` (fichier ignoré par Git). Android émulateur utilise `10.0.2.2`; sur téléphone, utiliser l'adresse Wi-Fi du PC, par exemple `http://192.168.1.22:8000`, avec les deux appareils sur le même réseau.

Le module de session conserve un jeton avec Expo SecureStore. L'authentification mobile et les prévisions sécurisées ne sont pas encore branchées, car l'API de démonstration utilise une clé serveur et cette clé ne doit pas être intégrée au binaire mobile. Pour démarrer : `scripts/08_start_mobile.ps1`, puis ouvrir le QR code avec Expo Go. `mobile/.env` définit `EXPO_PUBLIC_API_URL`; utiliser l’adresse LAN du PC et garder les deux appareils sur le même Wi-Fi. Le bundle Android a été généré par Metro (HTTP 200); aucun téléphone ou émulateur n’a été utilisé pour une vérification visuelle.
