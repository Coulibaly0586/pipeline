#!/usr/bin/env bash
# Chapitre 2 : valeurs par environnement ; une mise à jour, une mise à jour cassée, un retour arrière
source "$(dirname "$0")/lib.sh"
step=02-valeurs-mises-a-jour/steps/01-valeurs.md
block $step yaml 0 > charts/memo/values-staging.yaml
block $step yaml 1 > charts/memo/values-prod.yaml

helm upgrade memo charts/memo -n memo --set replicaCount=2 --wait --timeout 2m
if helm upgrade memo charts/memo -n memo --set replicaCount=2 --set image.tag=9.9.9 --wait --timeout 60s; then
  echo "la mise à jour cassée aurait dû échouer" >&2; exit 1
fi
helm rollback memo 2 -n memo --wait --timeout 2m
attendre http://127.0.0.1:8090/sante '"ok"'
