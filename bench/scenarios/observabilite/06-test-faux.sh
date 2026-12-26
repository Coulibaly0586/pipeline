#!/usr/bin/env bash
# Contre-test : un test qui attend « aucune alerte » pour 20 % d'erreurs doit échouer, et l'étape être refusée
source "$(dirname "$0")/lib.sh"
cp prometheus/slo.test.yml /tmp/slo.test.avant
python3 - <<'PY'
text = open("prometheus/slo.test.yml", encoding="utf-8").read()
debut = text.index("        exp_alerts:\n          - exp_labels:")
fin = text.index("  - name: 0,5 %")
open("prometheus/slo.test.yml", "w", encoding="utf-8").write(text[:debut] + "        exp_alerts: []\n\n" + text[fin:])
PY
