---
title: L'identité, les comptes et la clé
points: 35
checks:
  - name: "Le rôle AppRole paie : politique paie, jetons de 15 min (1 h au plus), secret_id à usage unique"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/auth/approle/role/paie | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['token_policies'], d['token_ttl'], d['token_max_ttl'], d['secret_id_num_uses'])"
    expect:
      equals: "['paie'] 900 3600 1"
  - name: "Le rôle database paie-lecture : comptes de 10 min (1 h au plus), sur la connexion memo"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/database/roles/paie-lecture | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['db_name'], d['default_ttl'], d['max_ttl'])"
    expect:
      equals: "memo 600 3600"
  - name: "Un compte paie-lecture lit les notes, sans pouvoir écrire"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); j=$(curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/database/creds/paie-lecture); U=$(echo "$j" | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['username'])"); P=$(echo "$j" | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['password'])"); L=$(echo "$j" | python3 -c "import json, sys; print(json.load(sys.stdin)['lease_id'])"); lire=$(docker compose exec -T -e PGPASSWORD="$P" postgres psql -h postgres -U "$U" -d memo -tAc 'select count(*) >= 0 from notes' 2>&1); ecrire=$(docker compose exec -T -e PGPASSWORD="$P" postgres psql -h postgres -U "$U" -d memo -tAc "insert into notes (texte) values ('x')" 2>&1 | grep -c "permission denied"); curl -s -H "X-Vault-Token: $T" -X PUT -d "{\"lease_id\": \"$L\"}" http://127.0.0.1:8200/v1/sys/leases/revoke > /dev/null; echo "lecture=$lire refus=$ecrire"
    expect:
      equals: "lecture=t refus=1"
  - name: "La clé Transit paie existe, et ne s'exporte pas"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/transit/keys/paie | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['type'], d['exportable'])"
    expect:
      equals: "aes256-gcm96 False"
hints:
  - "La connexion memo n'accepte que les rôles listés dans allowed_roles : ajoute paie-lecture, sans retirer memo-lecture."
  - "Réécrire database/config/memo redemande le mot de passe administrateur… que seul Vault connaît : utilise vault write database/config/memo allowed_roles=… seul, Vault garde le reste."
---

Crée ce qui donne vie à la politique :

- le rôle AppRole `paie` : la politique `paie`, des jetons de **15 minutes** (1 heure au plus), et des secret_id **à usage unique** ;
- le rôle `paie-lecture` du moteur database, sur la connexion `memo` : des comptes en **lecture seule** de **10 minutes** (1 heure au plus) ;
- la clé Transit `paie`.

Les vérifications demandent un compte `paie-lecture` et l'essaient (lecture permise, écriture refusée), puis le révoquent.
