## Sécuriser l'accès

> ⚠️ **Sans authentification, n'importe qui peut pousser ou tirer des images**, et remplacer ton image de production par une image piégée.

Distribution gère l'authentification **htpasswd** : un fichier d'utilisateurs avec des mots de passe hachés en **bcrypt**. Trois variables :

- `REGISTRY_AUTH=htpasswd`
- `REGISTRY_AUTH_HTPASSWD_REALM=…` (nom affiché)
- `REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd`

L'authentification basique envoie le mot de passe **à chaque requête** : en dehors de `localhost`, **TLS est obligatoire** (chapitre 21).

## `docker login`

- `docker login localhost:5000` authentifie et **stocke les identifiants** dans **`~/.docker/config.json`**.
- Par défaut, ils y sont **encodés en base64**, c'est-à-dire **en clair** : `base64 -d` suffit à les lire. Docker affiche un avertissement.
- Mieux : un **credential helper** (`pass`, `secretservice`, `osxkeychain`, `wincred`) déclaré par `"credsStore"` dans config.json.
- `docker logout localhost:5000` supprime l'entrée.

## Les bonnes pratiques

- **Jamais d'identifiants dans un Dockerfile** : ni ARG, ni ENV, ni COPY de config.json (chapitre 15).
- `--password-stdin` : le mot de passe ne reste pas dans l'historique du shell.
- En production : des **secrets** pour injecter les identifiants, et une **rotation** régulière des mots de passe.
