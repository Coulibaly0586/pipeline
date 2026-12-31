#!/usr/bin/env bash
# Contre-test : les en-têtes de sécurité seulement dans le bloc server (le piège de l'héritage d'add_header)
source "$(dirname "$0")/lib.sh"
python3 - "$S/memo-03.conf" > nginx/memo.conf <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read().replace("    include /etc/nginx/conf.d/securite.inc;\n", "")
entetes = open(sys.argv[1].replace("memo-03.conf", "securite.inc"), encoding="utf-8").read()
print(s.replace("  server_tokens off;\n", "  server_tokens off;\n" + "".join("  " + l + "\n" for l in entetes.splitlines())), end="")
PY
recharger
