# Fonctions communes aux scénarios du cours Ansible (machine jetable avec Docker).
# Dossier courant : ~/memo-ansible. Le contenu des fichiers vient des blocs du cours.
set -euo pipefail
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
export PATH="$HOME/.local/bin:$PATH"      # pipx installe ansible ici
export ANSIBLE_NOCOLOR=1
block() { python3 "$BENCH_REPO/bench/block.py" ansible "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }

# Insertion dans un fichier, autour d'une ligne repère ; le contenu arrive sur l'entrée standard.
#   insert_before / insert_after "<repère>" fichier
#   insert_task  "<repère>" fichier      avant le repère, suivi d'une ligne vide (une tâche YAML)
#   append_task  fichier                 à la fin, précédé d'une ligne vide
_EDIT_PY='
import os, sys
mode, marker, path, blank = sys.argv[1:5]
content = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n")
lines = open(path, encoding="utf-8").read().rstrip("\n").split("\n")
if mode == "append":
    lines += [""] + content
else:
    i = lines.index(marker)
    if mode == "before":
        lines[i:i] = content + [""] * int(blank)
    else:
        lines[i + 1:i + 1] = content
open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
'
_edit() { EDIT_CONTENT="$(cat)" python3 -c "$_EDIT_PY" "$@"; }
insert_before() { _edit before "$1" "$2" 0; }
insert_after() { _edit after "$1" "$2" 0; }
insert_task() { _edit before "$1" "$2" 1; }
append_task() { _edit append - "$1" 0; }

# Remplace une tâche YAML (de son « - name: » jusqu'à la tâche suivante) par le contenu reçu
replace_task() {
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
marker, path = sys.argv[1:3]
lines = open(path, encoding="utf-8").read().rstrip("\n").split("\n")
start = lines.index(marker)
indent = len(marker) - len(marker.lstrip())
end = start + 1
while end < len(lines) and not (lines[end].startswith(" " * indent + "- ") or (lines[end].strip() and len(lines[end]) - len(lines[end].lstrip()) < indent)):
    end += 1
while end > start + 1 and not lines[end - 1].strip():
    end -= 1
lines[start:end] = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n")
open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
PY
}

attendre_ssh() {
  for _ in $(seq 1 60); do
    ssh -i lab/cle -p "$1" -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
      -o ConnectTimeout=2 ansible@127.0.0.1 true 2> /dev/null && return 0
    sleep 2
  done
  echo "SSH ne répond pas sur le port $1" >&2; return 1
}

# Relance le playbook et exige changed=0 sur les deux serveurs (idempotence)
idempotent() {
  local out; out=$(ansible-playbook site.yml 2>&1)
  # Tous les serveurs de l'inventaire (2, puis 3 avec le projet final) : aucun n'a changé
  local total; total=$(grep -cE '^\S+\s+: ok=' <<< "$out")
  [ "$total" -ge 2 ] && [ "$(grep -cE 'changed=0 .*failed=0' <<< "$out")" = "$total" ] || { echo "$out" | tail -n 30 >&2; return 1; }
}
