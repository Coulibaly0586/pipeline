---
title: Versions et suppression
points: 40
checks:
  - name: "secret/memo/config a au moins 3 versions"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/metadata/memo/config | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['current_version'])"
    expect:
      gt: 2
  - name: "Seules les 5 dernières versions sont gardées"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/metadata/memo/config | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['max_versions'])"
    expect:
      equals: "5"
  - name: "La version courante est lisible (rien n'est resté supprimé)"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/data/memo/config | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['metadata']['deletion_time'] == '' and 'api_cle' in d['data'])"
    expect:
      equals: "True"
  - name: "historique.txt note la récupération (undelete)"
    run: |-
      grep -ci "undelete" historique.txt
    expect:
      gt: 0
hints:
  - "kv put remplace toutes les clés : pour n'en changer qu'une, kv patch."
  - "kv undelete prend le numéro de version : -versions=3."
---

Une rotation : la clé d'API change, le jeton du webhook reste le même.

```bash
cd ~/memo-vault
./vault kv patch secret/memo/config api_cle="$(openssl rand -hex 16)"
./vault kv get -field=api_cle secret/memo/config
./vault kv get -version=1 -field=api_cle secret/memo/config     # l'ancienne, toujours là
```

Une erreur : quelqu'un supprime le secret. Avec KV v2, c'est récupérable.

```bash
./vault kv delete secret/memo/config
./vault kv get secret/memo/config                     # plus de données, mais les métadonnées restent
./vault kv metadata get secret/memo/config            # deletion_time renseigné sur la dernière version
version=$(./vault kv metadata get -format=json secret/memo/config | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['current_version'])")
./vault kv undelete -versions="$version" secret/memo/config
./vault kv get -field=api_cle secret/memo/config      # revenu
```

Garder un historique sans fin n'est pas souhaitable pour un secret : limite-le aux 5 dernières versions.

```bash
./vault kv metadata put -max-versions=5 secret/memo/config
./vault kv patch secret/memo/config api_cle="$(openssl rand -hex 16)"
```

Note ce que tu as fait dans `historique.txt`, une ligne par opération, par exemple :

```text
patch : rotation de api_cle (version 2)
delete puis undelete de la version 2
metadata : max-versions 5, puis patch (version 3)
```

> 💡 `kv destroy` efface une version **définitivement** : à réserver au cas où un secret a été écrit par erreur au mauvais endroit.
