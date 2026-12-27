# Fonctions communes aux scénarios du cours Vault (machine jetable avec Docker).
# Dossier courant : ~/memo-vault. Le contenu des fichiers vient des blocs du cours.
set -euo pipefail
diagnostic() {
  # Court : le banc n'affiche que la fin de la sortie
  echo "--- diagnostic ---" >&2
  curl -s http://127.0.0.1:8200/v1/sys/seal-status 2>&1 | head -c 300 >&2; echo >&2
  for s in vault agent; do echo "[$s]" >&2; docker compose logs --tail 6 --no-log-prefix $s 2>&1 | cut -c1-250 >&2; done
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" vault "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }

# Insère le contenu reçu avant la première ligne exactement égale au repère, suivi d'une ligne vide
inserer_avant() {
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
path, marker = sys.argv[1:3]
lines = open(path, encoding="utf-8").read().split("\n")
i = lines.index(marker)
lines[i:i] = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n") + [""]
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY
}

attendre() {  # attendre <url> [motif] [secondes]
  local motif="${2:-}" fin=$(( SECONDS + ${3:-120} ))
  until out=$(curl -s "$1" 2> /dev/null) && grep -q -- "$motif" <<< "$out"; do
    (( SECONDS < fin )) || { echo "$1 : « $motif » absent après ${3:-120} s" >&2; return 1; }
    sleep 2
  done
}

# Le jeton root et les parts de la clé, depuis init.json (chapitre 1)
[ -f init.json ] && export VAULT_TOKEN=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])")
part() { python3 -c "import json; print(json.load(open('init.json'))['unseal_keys_b64'][$1])"; }
desceller() {  # desceller <part> <part> : après un redémarrage
  attendre http://127.0.0.1:8200/v1/sys/seal-status '"initialized":true' 60
  ./vault operator unseal "$(part "$1")" > /dev/null
  ./vault operator unseal "$(part "$2")" > /dev/null
  attendre http://127.0.0.1:8200/v1/sys/seal-status '"sealed":false' 30
}

# Un jeton AppRole, à partir d'un dossier qui contient role_id et secret_id
connexion() {
  python3 -c "import json; print(json.dumps({'role_id': open('$1/role_id').read().strip(), 'secret_id': open('$1/secret_id').read().strip()}))" \
    | curl -s -X POST -d @- http://127.0.0.1:8200/v1/auth/approle/login | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])"
}
