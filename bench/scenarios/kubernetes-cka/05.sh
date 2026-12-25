#!/usr/bin/env bash
# Chapitre 5 : PVC, un réplica en Recreate avec le volume, preuve de persistance
source "$(dirname "$0")/lib.sh"
block 05-volumes-persistants/steps/01-pvc.md yaml 0 > manifests/pvc.yaml
kubectl apply -f manifests/pvc.yaml
fusion="$(dirname "$0")/fusion.py"
block 05-volumes-persistants/steps/01-pvc.md yaml 1 | python3 "$fusion" manifests/deployment.yaml spec
block 05-volumes-persistants/steps/01-pvc.md yaml 2 | python3 "$fusion" manifests/deployment.yaml template
block 05-volumes-persistants/steps/01-pvc.md yaml 3 | python3 "$fusion" manifests/deployment.yaml container
kubectl apply -f manifests/deployment.yaml
$NS rollout status deployment/memo --timeout=180s
attendre_memo
curl -s -X POST -H 'Host: memo.localhost' -H 'Content-Type: application/json' \
  -d '{"texte": "Persistante sur Kubernetes"}' http://127.0.0.1:8088/notes
sleep 2
$NS delete pod -l app=memo
$NS rollout status deployment/memo --timeout=180s
attendre_memo
