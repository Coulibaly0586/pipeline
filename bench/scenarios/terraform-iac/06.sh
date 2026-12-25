#!/usr/bin/env bash
# Chapitre 6 : bloc terraform du module corrigé, script de vérification
source "$(dirname "$0")/lib.sh"
block 06-qualite-ci/steps/01-tflint.md hcl 0 > /tmp/bloc-terraform.hcl
python3 - <<'EOF'
from pathlib import Path
p = Path("modules/service/main.tf")
s = p.read_text(encoding="utf-8")
fin = s.index("\n}\n") + 3          # le premier bloc, « terraform { … } »
p.write_text(Path("/tmp/bloc-terraform.hcl").read_text(encoding="utf-8") + s[fin:], encoding="utf-8")
EOF
terraform fmt -check -recursive
block 06-qualite-ci/steps/02-verifier.md bash 0 > verifier.sh
chmod +x verifier.sh
