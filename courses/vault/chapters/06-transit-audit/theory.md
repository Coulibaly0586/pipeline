## Le chiffrement comme service

Chiffrer soi-même des données sensibles (un numéro de téléphone, une note privée) pose toujours la même question : **où ranger la clé ?** Dans le code, elle fuit ; dans un fichier, il faut la protéger, la changer, la distribuer.

Le moteur **Transit** répond autrement : la clé **ne quitte jamais Vault**. L'application envoie le texte, reçoit le texte chiffré, et le range dans sa base.

```
Mémo ── « note privée » (base64) ──► transit/encrypt/memo-notes ──► vault:v1:Ph8/TG82…
Mémo ◄── « note privée » ─────────── transit/decrypt/memo-notes ◄── vault:v1:Ph8/TG82…
```

- `vault:v1:` indique la **version de la clé** qui a chiffré ;
- après une **rotation**, les nouvelles données sont chiffrées en `v2`, les anciennes restent lisibles ;
- `rewrap` rechiffre une donnée avec la dernière version, **sans jamais la déchiffrer** côté application ;
- la politique de l'application donne `encrypt` et `decrypt`, mais pas la rotation ni l'export de la clé.

Une fuite de la base ne donne que des `vault:v2:…` : illisibles sans Vault.

## Le journal d'audit

Un **périphérique d'audit** (*audit device*) écrit chaque requête et chaque réponse : qui (le jeton, sa méthode d'authentification), quoi (le chemin, l'opération), quand, d'où.

```json
{"type": "response", "auth": {"display_name": "approle", "policies": ["default", "memo"]},
 "request": {"operation": "read", "path": "secret/data/memo/config", "remote_address": "172.20.0.5"},
 "response": {"data": {"data": {"api_cle": "hmac-sha256:9ee6f6f4…"}}}}
```

Les valeurs sensibles (jetons, secrets) sont remplacées par leur **HMAC** : le journal ne contient aucun secret, mais on peut vérifier si une valeur précise y apparaît (`sys/audit-hash`).

> ⚠️ Si **aucun** périphérique d'audit ne peut écrire (disque plein…), Vault **refuse les requêtes** plutôt que de servir des secrets sans trace. En production, on en active deux (un fichier et syslog, par exemple), et on envoie le journal vers un outil centralisé (Loki, un SIEM).
