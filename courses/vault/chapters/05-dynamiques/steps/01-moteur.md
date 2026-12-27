---
title: Vault, administrateur de PostgreSQL
points: 40
checks:
  - name: "La connexion memo du moteur database vise PostgreSQL, et sert le rôle memo-lecture"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/database/config/memo | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['plugin_name'], 'memo-lecture' in d['allowed_roles'])"
    expect:
      equals: "postgresql-database-plugin True"
  - name: "Le mot de passe administrateur de .env ne marche plus (Vault l'a changé)"
    run: |-
      docker compose exec -T -e PGPASSWORD="$(grep '^POSTGRES_PASSWORD=' .env | cut -d= -f2-)" postgres psql -h postgres -U postgres -d memo -tAc 'select 1' 2>&1 | grep -c "password authentication failed"
    expect:
      gt: 0
  - name: "Le rôle memo-lecture donne des comptes d'une heure (24 h au plus)"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/database/roles/memo-lecture | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(d['default_ttl'], d['max_ttl'])"
    expect:
      equals: "3600 86400"
  - name: "La table notes existe, avec au moins une note"
    run: |-
      docker compose exec -T postgres psql -U postgres -d memo -tAc 'select count(*) > 0 from notes'
    expect:
      equals: "t"
hints:
  - "psql -h postgres passe par le réseau, avec mot de passe ; sans -h, la connexion locale du conteneur est en « trust » (sans mot de passe)."
  - "allowed_roles limite les rôles de Vault qui peuvent utiliser cette connexion."
---

PostgreSQL rejoint la stack, avec un mot de passe administrateur aléatoire dans `.env` :

```bash
cd ~/memo-vault
echo "POSTGRES_PASSWORD=$(openssl rand -hex 16)" >> .env
chmod 600 .env
```

Le service, dans `compose.yaml` (avant `volumes:`) :

```yaml
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: memo
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?définis POSTGRES_PASSWORD dans .env}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped
```

et son volume, sous `volumes:` à la fin du fichier :

```yaml
  postgres_data:
```

```bash
docker compose up -d postgres
until docker compose exec -T postgres pg_isready -U postgres; do sleep 2; done
docker compose exec -T postgres psql -U postgres -d memo -c "CREATE TABLE notes (id serial PRIMARY KEY, texte text NOT NULL)"
docker compose exec -T postgres psql -U postgres -d memo -c "INSERT INTO notes (texte) VALUES ('Les secrets ont une date de fin')"
```

Le moteur, la connexion à la base, et le rôle :

```bash
./vault secrets enable database
./vault write database/config/memo \
  plugin_name=postgresql-database-plugin \
  allowed_roles=memo-lecture \
  connection_url='postgresql://{{username}}:{{password}}@postgres:5432/memo' \
  username=postgres \
  password="$(grep '^POSTGRES_PASSWORD=' .env | cut -d= -f2-)"

# Plus personne ne connaît le mot de passe administrateur, sauf Vault
./vault write -f database/rotate-root/memo

./vault write database/roles/memo-lecture \
  db_name=memo default_ttl=1h max_ttl=24h \
  creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; GRANT SELECT ON ALL TABLES IN SCHEMA public TO \"{{name}}\";"
```

Vérifie que l'ancien mot de passe est refusé, en passant par le réseau (`-h postgres`) :

```bash
docker compose exec -T -e PGPASSWORD="$(grep '^POSTGRES_PASSWORD=' .env | cut -d= -f2-)" \
  postgres psql -h postgres -U postgres -d memo -c 'select 1'      # password authentication failed
```

> ⚠️ `.env` contient maintenant un mot de passe périmé : c'est voulu. En production, l'administration de la base passe par Vault, ou par un compte de secours rangé à part (et surveillé).
