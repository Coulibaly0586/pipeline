---
title: AppRole, l'identité de Mémo
points: 40
checks:
  - name: "Le rôle memo donne la politique memo, pour 1 h au plus"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/auth/approle/role/memo | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['token_policies'], d['token_ttl'], d['token_max_ttl'])"
    expect:
      equals: "['memo'] 3600 3600"
  - name: "agent/secret_id n'est lisible que par toi (600)"
    run: |-
      stat -c %a agent/secret_id
    expect:
      equals: "600"
  - name: "role_id et secret_id donnent un jeton avec la politique memo"
    run: |-
      python3 -c "import json; print(json.dumps({'role_id': open('agent/role_id').read().strip(), 'secret_id': open('agent/secret_id').read().strip()}))" | curl -s -X POST -d @- http://127.0.0.1:8200/v1/auth/approle/login | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['token_policies'])"
    expect:
      contains: "'memo'"
hints:
  - "Le secret_id expire au bout de 24 h : en cas d'échec de connexion le lendemain, génère-en un nouveau (dernière commande)."
  - "umask 077 avant d'écrire le fichier, pour qu'il naisse en 600."
---

Active la méthode AppRole et crée le rôle de Mémo :

```bash
cd ~/memo-vault
./vault auth enable approle
./vault write auth/approle/role/memo \
  token_policies=memo token_ttl=1h token_max_ttl=1h \
  secret_id_ttl=24h
./vault read auth/approle/role/memo
```

Les deux morceaux, rangés dans `agent/` (le dossier de Vault Agent, au chapitre suivant) :

```bash
mkdir -p agent
./vault read -field=role_id auth/approle/role/memo/role-id > agent/role_id
umask 077
./vault write -f -field=secret_id auth/approle/role/memo/secret-id > agent/secret_id
umask 022
ls -l agent/
```

La connexion, comme le fera l'application, par l'API et **sans** le jeton root :

```bash
python3 -c "import json; print(json.dumps({'role_id': open('agent/role_id').read().strip(), 'secret_id': open('agent/secret_id').read().strip()}))" \
  | curl -s -X POST -d @- http://127.0.0.1:8200/v1/auth/approle/login | python3 -m json.tool
```

La réponse contient un `client_token`, avec les politiques `default` et `memo`, valable une heure.

> 💡 Pour remplacer un secret_id (expiré, ou soupçonné d'avoir fui) : `./vault write -f -field=secret_id auth/approle/role/memo/secret-id > agent/secret_id`, toujours sous `umask 077`.
