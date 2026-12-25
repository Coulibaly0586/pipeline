#!/usr/bin/env bash
# Chapitre 8, étape 1 : le script de sécurité du cours, conteneur arrêté, tout commité
source "$(dirname "$0")/lib.sh"
block 08-pipeline-securite/steps/01-script.md bash 0 > securite.sh
chmod +x securite.sh
./securite.sh
docker compose down
git add securite.sh && git commit -q -m "Pipeline de sécurité : sept barrières"
if [ -n "$(git status --porcelain)" ]; then git status --porcelain --ignored=no | sed "s/^/non commité : /" >&2; ls -la >&2; exit 1; fi
