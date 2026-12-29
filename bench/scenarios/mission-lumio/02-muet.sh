#!/usr/bin/env bash
# Contre-test : des tests qui ne vérifient que le déclenchement (pas de cas « rien ne sonne »)
source "$(dirname "$0")/lib.sh"
python3 - "$S/prometheus/alertes-test.yml" > prometheus/alertes-test.yml <<'PY'
import sys
texte = open(sys.argv[1], encoding="utf-8").read()
print(texte[: texte.rindex("  - interval: 1m")].rstrip())
PY
