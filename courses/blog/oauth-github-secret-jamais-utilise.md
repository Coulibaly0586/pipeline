---
title: "Connexion GitHub refusée : le secret qui n'a « jamais servi »"
date: 2026-12-30
type: erreur
resume: "L'identifiant est bon, l'adresse de retour aussi, GitHub renvoie bien vers le site, et la connexion échoue. Le secret du serveur n'est pas celui de l'application GitHub."
cours: devsecops
chapitre: 02-secrets
tags: [oauth, github, secrets, production]
auteur: Seydou Coulibaly
symptome: "{\"error\":\"incorrect_client_credentials\",\"error_description\":\"The client_id and/or client_secret passed are incorrect.\"}"
---

## Le symptôme

On met en production une connexion « Continuer avec GitHub ». Le bouton mène bien à GitHub, on autorise l'application, GitHub renvoie vers le site… qui affiche « GitHub a refusé la connexion ». Sur la page de l'application GitHub, le secret indique **Never used** et l'application compte **0 users**.

## La cause

Après l'autorisation, le serveur échange le code reçu contre un jeton, en présentant l'identifiant **et le secret** de l'application. GitHub répond alors (avec un code HTTP 200, ce qui le rend facile à rater) :

```json
{"error": "incorrect_client_credentials", "error_description": "The client_id and/or client_secret passed are incorrect."}
```

Le cas classique : on génère un **nouveau** secret sur GitHub après avoir rempli le fichier `.env`. Le serveur garde l'ancien, qui n'existe plus. Variante : un reste d'une valeur précédente collé devant (`a-Ov23li…`), ou un espace en trop.

## La solution

Comparer la fin du secret, sans jamais l'afficher en entier. GitHub montre les 8 derniers caractères (`*****d2e22107`) :

```bash
grep '^GITHUB_CLIENT_SECRET=' .env | tail -c 9
```

Pour en avoir le cœur net, demander directement à GitHub de juger le couple identifiant et secret, avec un faux code :

```bash
set -a && . ./.env && set +a
curl -s -X POST https://github.com/login/oauth/access_token -H 'Accept: application/json' \
  --data-urlencode "client_id=$GITHUB_CLIENT_ID" --data-urlencode "client_secret=$GITHUB_CLIENT_SECRET" \
  --data-urlencode code=test
```

`bad_verification_code` : le secret est bon (seul le faux code est refusé). `incorrect_client_credentials` : il est faux. Dans ce cas, génère un nouveau secret, recopie-le, et **redémarre** le service pour qu'il relise le fichier :

```bash
docker compose up -d --force-recreate backend
```

## Pour éviter que ça revienne

- Le serveur doit **journaliser le motif exact** renvoyé par GitHub (`incorrect_client_credentials`, `redirect_uri_mismatch`…), pas seulement « refusé » : c'est lui qui dit quoi corriger.
- Une application OAuth par environnement (local, production), chacune avec sa propre adresse de retour.
- Un secret ne se colle jamais dans une conversation, un ticket ou une capture d'écran : seulement dans le fichier `.env` du serveur, ou un coffre (Vault).
