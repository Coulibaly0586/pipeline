---
title: Chiffrer les notes avec Transit
points: 40
checks:
  - name: "La clé memo-notes existe, et a été tournée (version 2 ou plus)"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/transit/keys/memo-notes | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['type'], d['latest_version'] >= 2, d['exportable'])"
    expect:
      equals: "aes256-gcm96 True False"
  - name: "note-chiffree.txt est rechiffrée avec la dernière version, et se déchiffre"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); c=$(cat note-chiffree.txt); v=$(curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/transit/keys/memo-notes | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['latest_version'])"); case "$c" in "vault:v$v:"*) ;; *) echo "ancienne version"; exit 0 ;; esac; curl -s -H "X-Vault-Token: $T" -X POST -d "{\"ciphertext\": \"$c\"}" http://127.0.0.1:8200/v1/transit/decrypt/memo-notes | python3 -c "import base64, json, sys; print(base64.b64decode(json.load(sys.stdin)['data']['plaintext']).decode())"
    expect:
      equals: "Rendez-vous avec le banquier jeudi"
  - name: "Mémo chiffre et déchiffre, mais ne peut ni tourner ni lire la clé"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); t=$(curl -s -H "X-Vault-Token: $T" -X POST -d '{"policies": ["memo"], "ttl": "1m", "no_default_policy": true}' http://127.0.0.1:8200/v1/auth/token/create | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])"); curl -s -H "X-Vault-Token: $t" -X POST -d '{"paths": ["transit/encrypt/memo-notes", "transit/decrypt/memo-notes", "transit/keys/memo-notes/rotate", "transit/keys/memo-notes"]}' http://127.0.0.1:8200/v1/sys/capabilities-self | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['transit/encrypt/memo-notes'], d['transit/decrypt/memo-notes'], d['transit/keys/memo-notes/rotate'], d['transit/keys/memo-notes'])"
    expect:
      equals: "['update'] ['update'] ['deny'] ['deny']"
hints:
  - "Transit attend le texte en base64 : printf '…' | base64"
  - "Avec Transit, chiffrer et déchiffrer sont des écritures (POST) : la capacité est update."
---

Le moteur et la clé de Mémo :

```bash
cd ~/memo-vault
./vault secrets enable transit
./vault write -f transit/keys/memo-notes
./vault read transit/keys/memo-notes            # type aes256-gcm96, exportable false
```

Mémo peut chiffrer et déchiffrer avec cette clé, rien de plus : ajoute à `politiques/memo.hcl` …

```hcl
# Chiffrer et déchiffrer les notes privées, sans jamais voir la clé
path "transit/encrypt/memo-notes" {
  capabilities = ["update"]
}
path "transit/decrypt/memo-notes" {
  capabilities = ["update"]
}
```

… puis réécris la politique et chiffre une note avec le jeton de Mémo :

```bash
./vault policy write memo - < politiques/memo.hcl
jeton=$(python3 -c "import json; print(json.dumps({'role_id': open('agent/role_id').read().strip(), 'secret_id': open('agent/secret_id').read().strip()}))" \
  | curl -s -X POST -d @- http://127.0.0.1:8200/v1/auth/approle/login | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])")
VAULT_TOKEN="$jeton" ./vault write -field=ciphertext transit/encrypt/memo-notes \
  plaintext="$(printf 'Rendez-vous avec le banquier jeudi' | base64)" > note-chiffree.txt
cat note-chiffree.txt                                                 # vault:v1:…
VAULT_TOKEN="$jeton" ./vault write -field=plaintext transit/decrypt/memo-notes \
  ciphertext="$(cat note-chiffree.txt)" | base64 -d; echo
```

La rotation (un administrateur, avec le jeton root), puis le rechiffrement de la note :

```bash
./vault write -f transit/keys/memo-notes/rotate
./vault write -field=ciphertext transit/rewrap/memo-notes ciphertext="$(cat note-chiffree.txt)" > note-rechiffree.txt
mv note-rechiffree.txt note-chiffree.txt
cat note-chiffree.txt                                                 # vault:v2:…
```

Le rechiffrement n'a jamais fait sortir la note en clair : Vault l'a déchiffrée et rechiffrée en interne.
