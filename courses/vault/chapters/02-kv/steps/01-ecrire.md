---
title: Les premiers secrets de Mémo
points: 40
checks:
  - name: "Le moteur KV version 2 est monté sur secret/"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/sys/mounts | python3 -c "import json, sys; m=json.load(sys.stdin)['data']['secret/']; print(m['type'], m['options']['version'])"
    expect:
      equals: "kv 2"
  - name: "secret/memo/config contient api_cle et jeton_webhook"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/data/memo/config | python3 -c "import json, sys; print(sorted(json.load(sys.stdin)['data']['data']))"
    expect:
      equals: "['api_cle', 'jeton_webhook']"
  - name: "api-cle.txt contient une clé lue par l'API (32 caractères hexadécimaux)"
    run: |-
      grep -cxE '[0-9a-f]{32}' api-cle.txt
    expect:
      equals: "1"
hints:
  - "Le jeton root est dans VAULT_TOKEN ? Sinon : export VAULT_TOKEN=… (chapitre 1)."
  - "« permission denied » sur une lecture : le coffre a peut-être été redémarré et rescellé."
---

Active le moteur KV version 2 au chemin `secret/` :

```bash
cd ~/memo-vault
./vault secrets enable -path=secret kv-v2
./vault secrets list
```

Les secrets de Mémo, des valeurs aléatoires :

```bash
./vault kv put secret/memo/config api_cle="$(openssl rand -hex 16)" jeton_webhook="$(openssl rand -hex 24)"
./vault kv get secret/memo/config
./vault kv get -field=api_cle secret/memo/config
```

Une application ne passe pas par le CLI : elle appelle l'API, avec son jeton. Lis le même secret avec `curl`, et garde la valeur dans `api-cle.txt` :

```bash
curl -s -H "X-Vault-Token: $VAULT_TOKEN" http://127.0.0.1:8200/v1/secret/data/memo/config | python3 -m json.tool
curl -s -H "X-Vault-Token: $VAULT_TOKEN" http://127.0.0.1:8200/v1/secret/data/memo/config \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['data']['api_cle'])" > api-cle.txt
```

Remarque le `data/` dans l'URL, absent de la commande `kv get` : il revient dans les politiques.
