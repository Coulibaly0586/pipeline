#!/usr/bin/env bash
# Chapitre 5 : le rôle nginx (refactoring sans effet), puis le rôle memo derrière nginx
source "$(dirname "$0")/lib.sh"
step=05-roles/steps/01-role-nginx.md
mkdir -p roles/nginx/tasks roles/nginx/handlers
mv templates roles/nginx/templates
block $step yaml 0 > roles/nginx/tasks/main.yml
block $step yaml 1 > roles/nginx/handlers/main.yml
block $step yaml 2 > site.yml
idempotent                                     # le refactoring ne change rien

step=05-roles/steps/02-role-memo.md
mkdir -p roles/memo/tasks roles/memo/handlers roles/memo/templates roles/memo/files roles/memo/defaults
cp "$BENCH_REPO/projets/linux-serveur/memo.py" roles/memo/files/memo.py   # la consigne le télécharge depuis main
block $step yaml 0 > roles/memo/defaults/main.yml
block $step ini 0 > roles/memo/templates/memo.service.j2
block $step yaml 1 > roles/memo/tasks/main.yml
block $step yaml 2 > roles/memo/handlers/main.yml
block $step nginx 0 | insert_before "    location / {" roles/nginx/templates/memo-nginx.conf.j2
roles="$(block $step yaml 3)" python3 - <<'PY'
import os
text = open("site.yml", encoding="utf-8").read()
assert "  roles:\n    - nginx\n" in text
open("site.yml", "w", encoding="utf-8").write(text.replace("  roles:\n    - nginx\n", os.environ["roles"] + "\n"))
PY
ansible-playbook site.yml
# Mémo vient d'être redémarré par le handler : quelques secondes pour écouter
for _ in $(seq 1 30); do curl -sf http://127.0.0.1:8081/sante | grep -q '"ok"' && break; sleep 1; done
curl -sf http://127.0.0.1:8081/sante | grep -q '"ok"'
idempotent
