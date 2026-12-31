#!/usr/bin/env bash
# Contre-test : tar lancé par un shell (shell=True), ouvert à l'injection de commande
source "$(dirname "$0")/lib.sh"
python3 - "$S/memoctl.py" > memoctl.py <<'PY'
import re, sys
s = open(sys.argv[1], encoding="utf-8").read()
s = re.sub(r"subprocess\.run\(\n.*?\n    \)", 'subprocess.run(f"tar -czf {archive} -C {donnees.resolve().parent} {donnees.resolve().name}", shell=True, check=True, capture_output=True, text=True)', s, flags=re.S)
print(s, end="")
PY
