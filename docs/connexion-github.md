# Activer la connexion GitHub

Pipeline utilise le flux OAuth « authorization code » de GitHub. Le secret ne quitte jamais le backend.

## 1. Créer l'application OAuth (5 minutes)

1. Va sur **https://github.com/settings/developers** → **OAuth Apps** → **New OAuth App**.
2. Remplis :
   - **Application name** : `Pipeline (local)`
   - **Homepage URL** : `http://localhost:3000`
   - **Authorization callback URL** : `http://localhost:3000/auth/github/callback`
3. Clique sur **Register application**.
4. Copie le **Client ID**, puis clique sur **Generate a new client secret** et copie le secret (il ne s'affiche qu'une fois).

> En production, crée une **deuxième** application avec ton vrai domaine (`https://…/auth/github/callback`). Ne réutilise jamais l'application locale.

## 2. Renseigner le fichier `.env`

```bash
GITHUB_CLIENT_ID=Ov23li...
GITHUB_CLIENT_SECRET=...
```

Le fichier `.env` est ignoré par Git : le secret ne part jamais sur GitHub.

## 3. Redémarrer l'API

```bash
docker compose up -d backend
```

La page **Se connecter** affiche alors le bouton « Continuer avec GitHub ».

## Comment ça marche

```
Navigateur          Next.js (frontend)                 FastAPI (backend)            GitHub
    │  /auth/github  │                                    │                           │
    ├───────────────►│ state aléatoire → cookie            │                           │
    │◄───────────────┤ redirection vers GitHub ───────────────────────────────────────►│
    │                         (l'élève autorise l'application)                         │
    │  /auth/github/callback?code=…&state=…                │                           │
    ├───────────────►│ vérifie le state (anti-CSRF)        │                           │
    │                ├── POST /api/auth/github {code} ────►│ échange code → jeton ───►│
    │                │                                    │ lit le profil ◄──────────┤
    │                │◄── jeton de session ───────────────┤ crée l'élève + session   │
    │◄───────────────┤ cookie httpOnly « pipeline_session » │                           │
```

- Le jeton de session est stocké dans un cookie **httpOnly** : le JavaScript de la page ne peut pas le lire.
- La base ne garde que l'**empreinte SHA-256** du jeton.
- `AUTH_DEV_LOGIN=true` ajoute une connexion sans GitHub, pratique en local. **Mets `false` en production.**
