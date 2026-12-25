---
title: Écrire le script d'entrée entrypoint.sh
points: 20
checks:
  - name: "entrypoint.sh est exécutable"
    run: |-
      test -x strapi/entrypoint.sh
  - name: "Le script se termine par exec \"$@\""
    run: |-
      grep -Eq '^exec "\$@"' strapi/entrypoint.sh
  - name: "Le script est en fins de ligne LF (pas de \\r Windows)"
    run: |-
      ! grep -q $'\r' strapi/entrypoint.sh
hints:
  - "`chmod +x entrypoint.sh` rend le script exécutable."
  - "Si tu as édité le fichier sous Windows : `sed -i 's/\\r$//' entrypoint.sh` retire les \\r."
---

Crée **`~/nourri/strapi/entrypoint.sh`**. Il fait trois choses : vérifier les secrets, attendre Postgres, puis lancer le CMD.

```sh
#!/bin/sh
# 1. Vérifie que les secrets obligatoires sont présents
# 2. Attend que PostgreSQL accepte les connexions TCP
# 3. Lance la commande passée en CMD (exec => PID 1, signaux OK)
set -e

for var in APP_KEYS API_TOKEN_SALT ADMIN_JWT_SECRET TRANSFER_TOKEN_SALT JWT_SECRET ENCRYPTION_KEY; do
  eval "val=\${$var}"
  if [ -z "$val" ]; then
    echo "[entrypoint] ERREUR : la variable $var n'est pas définie" >&2
    exit 1
  fi
done

DB_HOST="${DATABASE_HOST:-postgres}"
DB_PORT="${DATABASE_PORT:-5432}"
echo "[entrypoint] Attente de PostgreSQL sur ${DB_HOST}:${DB_PORT}..."
i=0
until nc -z "$DB_HOST" "$DB_PORT" 2>/dev/null; do
  i=$((i+1))
  if [ "$i" -ge 60 ]; then
    echo "[entrypoint] PostgreSQL injoignable après 60s" >&2
    exit 1
  fi
  sleep 1
done
echo "[entrypoint] PostgreSQL disponible, démarrage de Strapi"

exec "$@"
```

```bash
chmod +x ~/nourri/strapi/entrypoint.sh
```

⚠️ Ce fichier doit rester en fins de ligne **LF**. En CRLF (Windows), le conteneur affiche `/bin/sh^M: not found`.
