# shellcheck shell=bash
# lib.sh : la bibliothèque commune de memo-ops (rien n'est exécuté au chargement)

# journal NIVEAU message… : une ligne horodatée, sur la sortie d'erreur
journal() {
  local niveau="$1"
  shift
  printf '%s [%s] %s\n' "$(date +%Y-%m-%dT%H:%M:%S)" "$niveau" "$*" >&2
}

# mourir message… : journalise une erreur et arrête le script (code 1)
mourir() {
  journal ERREUR "$@"
  exit 1
}

# memo_url : l'adresse de Mémo (MEMO_URL, ou le Mémo local)
memo_url() {
  echo "${MEMO_URL:-http://127.0.0.1:8097}"
}
