# Fonctions communes aux scénarios du cours MLOps. Dossier courant : ~/kori.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
P="$(cd "$(dirname "${BASH_SOURCE[0]}")/projet" && pwd)"
# Le banc n'affiche que la fin de la sortie : le diagnostic vient en dernier
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; docker compose logs --tail 5 2>&1 | tail -n 15 >&2 || true' ERR
M=http://127.0.0.1:5010/api/2.0/mlflow

block() { python3 "$BENCH_REPO/bench/block.py" mlops "$@"; }

# contient <fichier> <bloc…> : chaque ligne du bloc du cours (sauf les commentaires et les « à toi ») figure dans la solution du banc
contient() {
  local fichier=$1; shift
  block "$@" | python3 -c "
import sys
lignes = open(sys.argv[1], encoding='utf-8').read().splitlines()
absentes = [l for l in sys.stdin.read().splitlines() if l.strip() and not l.strip().startswith('#') and 'à toi' not in l and l not in lignes]
sys.exit('le bloc ' + ' '.join(sys.argv[2:]) + ' a des lignes absentes de ' + sys.argv[1] + ' : ' + repr(absentes[:3]) if absentes else 0)" "$fichier" "$@"
}

executer() { docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/travail" kori-entrainement "$@"; }
outil() { docker compose run --rm -T entrainement "$@"; }

# version_de <algo> <donnees> : la dernière version du registre entraînée ainsi
version_de() {
  python3 - "$1" "$2" <<'PY'
import json, sys, urllib.request as u
M = "http://127.0.0.1:5010/api/2.0/mlflow"
versions = json.load(u.urlopen(M + "/model-versions/search?filter=" + u.quote("name='risque-credit'")))["model_versions"]
trouvees = []
for v in versions:
    run = json.load(u.urlopen(M + "/runs/get?run_id=" + v["run_id"]))["run"]
    p = {x["key"]: x["value"] for x in run["data"]["params"]}
    if p.get("algo") == sys.argv[1] and p.get("donnees") == sys.argv[2]:
        trouvees.append(int(v["version"]))
if not trouvees:
    sys.exit(f"aucune version {sys.argv[1]} sur {sys.argv[2]}")
print(max(trouvees))
PY
}

poser_alias() {  # poser_alias <alias> <version>
  curl -sf -X POST -H 'Content-Type: application/json' \
    -d "{\"name\": \"risque-credit\", \"alias\": \"$1\", \"version\": \"$2\"}" "$M/registered-models/alias" > /dev/null
}

recharger() { curl -sf -X POST http://127.0.0.1:8010/recharger > /dev/null; }

attendre_cmd() {  # attendre_cmd <secondes> <commande…>
  local s=$1; shift
  for _ in $(seq "$s"); do "$@" > /dev/null 2>&1 && return 0; sleep 1; done
  echo "toujours faux après $s s : $*" >&2; return 1
}
