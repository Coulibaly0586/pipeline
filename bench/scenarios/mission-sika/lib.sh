# Fonctions communes aux scénarios de la mise en situation Sika. Dossier courant : ~/sika.
# La solution de référence est dans solution/ : dans une mission, l'élève écrit tout lui-même.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
# Le banc n'affiche que la fin de la sortie : le diagnostic vient en dernier
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; docker compose logs --tail 5 2>&1 | tail -n 15 >&2 || true' ERR
M=http://127.0.0.1:5020/api/2.0/mlflow
git config --global user.name > /dev/null 2>&1 || git config --global user.name "Banc d'essai"
git config --global user.email > /dev/null 2>&1 || git config --global user.email "banc@example.org"

block() { python3 "$BENCH_REPO/bench/block.py" mission-sika "$@"; }
outil() { docker compose run --rm -T outils "$@"; }
commit() { git add -A && git commit -q -m "$1"; }

# version_de <algo> <donnees> : la dernière version du registre entraînée ainsi
version_de() {
  python3 - "$1" "$2" <<'PY'
import json, sys, urllib.parse as p, urllib.request as u
M = "http://127.0.0.1:5020/api/2.0/mlflow"
versions = json.load(u.urlopen(M + "/model-versions/search?max_results=500&filter=" + p.quote("name='detection-fraude'")))["model_versions"]
trouvees = []
for v in versions:
    run = json.load(u.urlopen(M + "/runs/get?run_id=" + v["run_id"]))["run"]
    pa = {x["key"]: x["value"] for x in run["data"]["params"]}
    if pa.get("algo") == sys.argv[1] and pa.get("donnees") == sys.argv[2]:
        trouvees.append(int(v["version"]))
if not trouvees:
    sys.exit(f"aucune version {sys.argv[1]} sur {sys.argv[2]}")
print(max(trouvees))
PY
}

champion() { curl -sf "$M/registered-models/alias?name=detection-fraude&alias=champion" | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"; }

poser_alias() {  # poser_alias <alias> <version>
  curl -sf -X POST -H 'Content-Type: application/json' \
    -d "{\"name\": \"detection-fraude\", \"alias\": \"$1\", \"version\": \"$2\"}" "$M/registered-models/alias" > /dev/null
}

recharger() { curl -sf -X POST http://127.0.0.1:8020/recharger > /dev/null; }
