# Fonctions communes aux scénarios. Variables fournies par bench/run.py :
#   BENCH_FILES  les fichiers extraits du cours (bench/extract.py)
#   BENCH_REPO   la racine du dépôt
# Le dossier courant est le dossier de travail de l'élève (~/nourri).
set -euo pipefail

STRAPI_ENV=(-e APP_KEYS=a,b,c,d -e API_TOKEN_SALT=s -e ADMIN_JWT_SECRET=s
            -e TRANSFER_TOKEN_SALT=s -e JWT_SECRET=s -e ENCRYPTION_KEY=s -e DATABASE_PASSWORD=nourri)

# Attend la ligne de démarrage de Strapi (conteneur « strapi » ou service Compose)
wait_strapi() {
  for _ in $(seq 1 120); do
    if { [ "${1:-}" = compose ] && docker compose logs strapi 2>&1 || docker logs strapi 2>&1; } \
        | grep -q 'Strapi started successfully'; then
      return 0
    fi
    sleep 2
  done
  echo "Strapi n'a pas démarré en 4 minutes" >&2
  { [ "${1:-}" = compose ] && docker compose logs --tail 40 strapi || docker logs --tail 40 strapi; } >&2
  return 1
}

# Attend qu'une URL réponde (code HTTP < 500)
wait_url() {
  for _ in $(seq 1 60); do
    code=$(curl -sk -o /dev/null -w '%{http_code}' "$@" || true)
    [ "${code:-000}" != 000 ] && [ "$code" -lt 500 ] && return 0
    sleep 2
  done
  echo "pas de réponse : $*" >&2
  return 1
}
