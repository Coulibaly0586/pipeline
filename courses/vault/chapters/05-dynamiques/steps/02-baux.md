---
title: Des comptes à la demande, et leurs baux
points: 40
checks:
  - name: "La politique memo permet de demander des comptes memo-lecture"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); t=$(curl -s -H "X-Vault-Token: $T" -X POST -d '{"policies": ["memo"], "ttl": "1m", "no_default_policy": true}' http://127.0.0.1:8200/v1/auth/token/create | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])"); curl -s -H "X-Vault-Token: $t" -X POST -d '{"paths": ["database/creds/memo-lecture"]}' http://127.0.0.1:8200/v1/sys/capabilities-self | python3 -c "import json, sys; print(json.load(sys.stdin)['database/creds/memo-lecture'])"
    expect:
      equals: "['read']"
  - name: "Un compte memo-lecture lit les notes, mais ne peut pas en écrire"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); j=$(curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/database/creds/memo-lecture); U=$(echo "$j" | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['username'])"); P=$(echo "$j" | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['password'])"); L=$(echo "$j" | python3 -c "import json, sys; print(json.load(sys.stdin)['lease_id'])"); lire=$(docker compose exec -T -e PGPASSWORD="$P" postgres psql -h postgres -U "$U" -d memo -tAc 'select count(*) > 0 from notes' 2>&1); ecrire=$(docker compose exec -T -e PGPASSWORD="$P" postgres psql -h postgres -U "$U" -d memo -tAc "insert into notes (texte) values ('x')" 2>&1 | grep -c "permission denied"); curl -s -H "X-Vault-Token: $T" -X PUT -d "{\"lease_id\": \"$L\"}" http://127.0.0.1:8200/v1/sys/leases/revoke > /dev/null; echo "lecture=$lire refus=$ecrire"
    expect:
      equals: "lecture=t refus=1"
  - name: "Le compte de identifiants.json a été révoqué : il n'existe plus dans PostgreSQL"
    run: |-
      U=$(python3 -c "import json; print(json.load(open('identifiants.json'))['data']['username'])"); [ -n "$U" ] && docker compose exec -T postgres psql -U postgres -d memo -tAc "select count(*) from pg_roles where rolname = '$U'"
    expect:
      equals: "0"
hints:
  - "Le compte a été créé par le jeton de Mémo : son nom commence par v-approle-memo-lec."
  - "vault lease revoke prend le lease_id complet : database/creds/memo-lecture/…"
---

Mémo a le droit de demander des comptes : ajoute ce chemin à `politiques/memo.hcl`, puis réécris la politique.

```hcl
# Des comptes PostgreSQL en lecture seule, créés à la demande
path "database/creds/memo-lecture" {
  capabilities = ["read"]
}
```

```bash
cd ~/memo-vault
./vault policy write memo - < politiques/memo.hcl
```

Un compte, demandé **avec le jeton de Mémo** (connexion AppRole, comme l'agent) :

```bash
jeton=$(python3 -c "import json; print(json.dumps({'role_id': open('agent/role_id').read().strip(), 'secret_id': open('agent/secret_id').read().strip()}))" \
  | curl -s -X POST -d @- http://127.0.0.1:8200/v1/auth/approle/login | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])")
umask 077
VAULT_TOKEN="$jeton" ./vault read -format=json database/creds/memo-lecture > identifiants.json
umask 022
python3 -m json.tool identifiants.json
```

Essaie-le : lecture permise, écriture refusée.

```bash
U=$(python3 -c "import json; print(json.load(open('identifiants.json'))['data']['username'])")
P=$(python3 -c "import json; print(json.load(open('identifiants.json'))['data']['password'])")
docker compose exec -T -e PGPASSWORD="$P" postgres psql -h postgres -U "$U" -d memo -c 'select * from notes'
docker compose exec -T -e PGPASSWORD="$P" postgres psql -h postgres -U "$U" -d memo -c "insert into notes (texte) values ('non')"   # permission denied
```

Le bail : sa durée, puis sa révocation (un incident, une instance arrêtée…).

```bash
bail=$(python3 -c "import json; print(json.load(open('identifiants.json'))['lease_id'])")
./vault lease lookup "$bail"            # ttl : un peu moins d'une heure
./vault lease revoke "$bail"
docker compose exec -T -e PGPASSWORD="$P" postgres psql -h postgres -U "$U" -d memo -c 'select 1'   # le compte n'existe plus
```

> 💡 En cas d'incident, `./vault lease revoke -prefix database/creds/memo-lecture` supprime **tous** les comptes créés par ce rôle, d'un coup.
