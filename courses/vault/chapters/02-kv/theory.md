## Les moteurs de secrets

Un moteur de secrets est **monté à un chemin**, comme un disque : tout ce qui commence par ce chemin lui est confié.

```
secret/      → kv (version 2)       des secrets rangés, versionnés
database/    → database             des identifiants créés à la demande (chapitre 5)
transit/     → transit              du chiffrement, sans rien stocker (chapitre 6)
```

On peut monter plusieurs fois le même moteur à des chemins différents (`equipe-a/`, `equipe-b/`), avec des réglages différents.

## KV version 2

Le moteur **KV** (*key/value*) range des secrets sous forme de paires clé/valeur, à un chemin : `secret/memo/config` contient par exemple `api_cle` et `jeton_webhook`.

La **version 2** garde l'historique :

| Commande | Effet |
|---|---|
| `kv put` | une nouvelle version (remplace **toutes** les clés du secret) |
| `kv patch` | une nouvelle version, en ne changeant que les clés données |
| `kv get -version=1` | relit une ancienne version |
| `kv delete` | suppression **douce** de la dernière version : récupérable |
| `kv undelete -versions=N` | la récupère |
| `kv destroy -versions=N` | efface définitivement une version |
| `kv metadata put -max-versions=5` | ne garder que les 5 dernières |

## Le CLI et l'API

Le CLI n'est qu'un client de l'**API HTTP** de Vault. Une application, elle, appelle l'API directement, avec son jeton dans l'en-tête `X-Vault-Token`.

Attention au chemin : avec KV v2, le CLI écrit `secret/memo/config`, mais l'API sépare les données et les métadonnées.

```
CLI : vault kv get secret/memo/config
API : GET /v1/secret/data/memo/config          les valeurs
      GET /v1/secret/metadata/memo/config      les versions, les dates
```

Ce `data/` revient dans les **politiques** (chapitre 3) : c'est le chemin de l'API qu'elles protègent.
