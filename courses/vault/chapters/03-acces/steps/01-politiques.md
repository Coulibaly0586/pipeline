---
title: Une politique pour Mémo
points: 40
checks:
  - name: "La politique memo existe, écrite depuis politiques/memo.hcl"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/sys/policies/acl/memo | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['policy'].strip() == open('politiques/memo.hcl').read().strip())"
    expect:
      equals: "True"
  - name: "Un jeton memo lit secret/data/memo/config, et rien d'autre"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); t=$(curl -s -H "X-Vault-Token: $T" -X POST -d '{"policies": ["memo"], "ttl": "1m", "no_default_policy": true}' http://127.0.0.1:8200/v1/auth/token/create | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])"); curl -s -H "X-Vault-Token: $t" -X POST -d '{"paths": ["secret/data/memo/config", "secret/data/paie/config", "secret/metadata/memo/config"]}' http://127.0.0.1:8200/v1/sys/capabilities-self | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['secret/data/memo/config'], d['secret/data/paie/config'], d['secret/metadata/memo/config'])"
    expect:
      equals: "['read'] ['deny'] ['deny']"
  - name: "essai-politique.txt garde le refus d'écriture"
    run: |-
      grep -c "permission denied" essai-politique.txt
    expect:
      gt: 0
hints:
  - "Le chemin de la politique est celui de l'API : secret/data/memo/*."
  - "vault policy write memo - lit la politique sur l'entrée standard : ./vault policy write memo - < politiques/memo.hcl"
---

La politique de Mémo, `politiques/memo.hcl` : lire ses secrets, et rien d'autre.

```bash
cd ~/memo-vault && mkdir -p politiques
```

```hcl
# Mémo lit ses secrets, rien d'autre (ni écriture, ni liste, ni métadonnées)
path "secret/data/memo/*" {
  capabilities = ["read"]
}
```

Le fichier est envoyé sur l'entrée standard du CLI (il tourne dans le conteneur, qui ne voit pas tes fichiers) :

```bash
./vault policy write memo - < politiques/memo.hcl
./vault policy read memo
```

Avant de confier un jeton, on vérifie ce qu'il peut faire :

```bash
jeton=$(./vault token create -policy=memo -ttl=15m -field=token)
./vault token capabilities "$jeton" secret/data/memo/config     # read
./vault token capabilities "$jeton" secret/data/paie/config     # deny
```

Puis on l'essaie, et on garde la trace du refus d'écriture :

```bash
VAULT_TOKEN="$jeton" ./vault kv get -field=jeton_webhook secret/memo/config
VAULT_TOKEN="$jeton" ./vault kv put secret/memo/config api_cle=pirate 2>&1 | tee essai-politique.txt
./vault token revoke "$jeton"
```

`VAULT_TOKEN="$jeton" ./vault …` ne change le jeton que pour cette commande : ta session garde le jeton root.
