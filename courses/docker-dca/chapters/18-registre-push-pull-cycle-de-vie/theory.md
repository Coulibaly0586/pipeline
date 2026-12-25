## Les opérations essentielles

| Opération | Commande |
|---|---|
| Rechercher | ⚠️ `docker search` interroge **Docker Hub**, pas Distribution, qui n'a pas d'API de recherche. Sur un registre privé : l'API V2 (`/v2/_catalog`, `/v2/<dépôt>/tags/list`) |
| Télécharger | `docker pull localhost:5000/nourri-nextjs:1.0.0` |
| Pousser | `docker push localhost:5000/nourri-nextjs:1.0.0` |

**Le push est intelligent** : Docker n'envoie que les layers absents du registre (« Layer already exists »). Deux images basées sur `node:22-alpine` partagent ces layers dans le registre aussi.

## Tag ou digest ?

- **Tag** (`1.0.0`, `latest`) : une **étiquette mobile**, qu'on peut déplacer sur une autre image.
- **Digest** (`sha256:ab12…`) : l'**empreinte du contenu**, immuable. `docker pull …@sha256:ab12…` garantit d'obtenir **exactement** la même image.

## Le cycle de vie

```
 build → tag → push → pull → run → … → suppression
```

Une **dangling image** est une image dont le tag a été déplacé sur une nouvelle version : elle devient `<none>:<none>`, n'est plus référencée, et occupe de la place pour rien.

## Supprimer dans le registre : en 2 temps

1. **Supprimer le manifest** via l'API : `DELETE /v2/<dépôt>/manifests/<digest>`. Il faut `REGISTRY_STORAGE_DELETE_ENABLED=true`, et on supprime **par digest**, pas par tag.
2. **Garbage collect** : libère vraiment les layers orphelins sur le disque.

> ⚠️ Le DELETE seul **ne libère aucun espace** : il retire la référence, les layers restent jusqu'au garbage collect.

**Stratégie de rétention** : garder seulement les versions utiles (par exemple les 5 dernières et celle en production), et supprimer les autres régulièrement, par un script ou une tâche planifiée.
