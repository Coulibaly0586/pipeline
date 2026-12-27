#!/usr/bin/env bash
# Projet final, parties 2 et 3 : le rôle durcissement, appliqué par site.yml avec son tag
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
rm -rf roles/durcissement && cp -r "$P/durcissement" roles/durcissement
python3 - <<'PY'
from pathlib import Path
p = Path("site.yml"); s = p.read_text(encoding="utf-8")
if "role: durcissement" not in s:
    s = s.replace("  roles:\n", "  roles:\n    - role: durcissement\n      tags: durcissement\n", 1)
p.write_text(s, encoding="utf-8")
PY
ansible-playbook site.yml
idempotent
ansible-lint --offline
