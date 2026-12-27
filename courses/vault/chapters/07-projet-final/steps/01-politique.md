---
title: Le secret et la politique de la Paie
points: 35
checks:
  - name: "secret/paie/config contient cle_banque"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/data/paie/config | python3 -c "import json, sys; print('cle_banque' in json.load(sys.stdin)['data']['data'])"
    expect:
      equals: "True"
  - name: "La politique paie est celle de politiques/paie.hcl"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/sys/policies/acl/paie | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['policy'].strip() == open('politiques/paie.hcl').read().strip())"
    expect:
      equals: "True"
  - name: "Un jeton paie a exactement les droits demandés"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); t=$(curl -s -H "X-Vault-Token: $T" -X POST -d '{"policies": ["paie"], "ttl": "1m"}' http://127.0.0.1:8200/v1/auth/token/create | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])"); curl -s -H "X-Vault-Token: $t" -X POST -d '{"paths": ["secret/data/paie/config", "database/creds/paie-lecture", "transit/encrypt/paie", "transit/decrypt/paie"]}' http://127.0.0.1:8200/v1/sys/capabilities-self | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['secret/data/paie/config'], d['database/creds/paie-lecture'], d['transit/encrypt/paie'], d['transit/decrypt/paie'])"
    expect:
      equals: "['read'] ['read'] ['update'] ['update']"
  - name: "… et rien de Mémo, ni la gestion de la clé"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); t=$(curl -s -H "X-Vault-Token: $T" -X POST -d '{"policies": ["paie"], "ttl": "1m"}' http://127.0.0.1:8200/v1/auth/token/create | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])"); curl -s -H "X-Vault-Token: $t" -X POST -d '{"paths": ["secret/data/memo/config", "secret/metadata/paie/config", "database/creds/memo-lecture", "transit/encrypt/memo-notes", "transit/keys/paie/rotate", "transit/keys/paie"]}' http://127.0.0.1:8200/v1/sys/capabilities-self | python3 -c "import json, sys; d=json.load(sys.stdin); print(sorted({c for p in ['secret/data/memo/config', 'secret/metadata/paie/config', 'database/creds/memo-lecture', 'transit/encrypt/memo-notes', 'transit/keys/paie/rotate', 'transit/keys/paie'] for c in d[p]}))"
    expect:
      equals: "['deny']"
hints:
  - "Quatre chemins dans la politique, chacun avec la seule capacité nécessaire."
  - "Rappel : avec KV v2, la politique vise secret/data/… ; avec Transit, chiffrer est un update."
---

Range la clé bancaire de l'équipe, puis écris la politique `paie` dans `politiques/paie.hcl` et charge-la dans Vault.

Les vérifications créent un jeton qui porte la seule politique `paie`, et testent ce qu'il peut faire sur :

| Chemin | Attendu |
|---|---|
| `secret/data/paie/config` | `read` |
| `database/creds/paie-lecture` | `read` |
| `transit/encrypt/paie`, `transit/decrypt/paie` | `update` |
| les secrets de Mémo, les métadonnées KV, la rotation et la lecture de la clé `paie` | refusé |

Les rôles et la clé eux-mêmes viennent à l'étape suivante : une politique peut viser des chemins qui n'existent pas encore.
