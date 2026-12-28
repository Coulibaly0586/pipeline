#!/usr/bin/env bash
# Projet final, étape 3 : un changement par merge request, fusionné, livré en recette
source "$(dirname "$0")/lib.sh"
bash -euo pipefail "$(dirname "$0")/projet/merge-request.sh"
attendre_pipeline "$(git -C stats rev-parse HEAD)" success "" stats
until api "projects/root%2Fstats/merge_requests/1/merge" -X PUT | python3 -c "import json, sys; sys.exit(json.load(sys.stdin).get('state') != 'merged')"; do sleep 5; done
git -C stats switch -q main && git -C stats pull -q
attendre_pipeline "$(git -C stats rev-parse HEAD)" success main stats
