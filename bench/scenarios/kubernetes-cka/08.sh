#!/usr/bin/env bash
# Chapitre 8 : le manifeste cassé du cours, diagnostic, deux corrections
source "$(dirname "$0")/lib.sh"
block 08-depanner/steps/01-panne.md yaml 0 > manifests/memo-casse.yaml
kubectl apply -f manifests/memo-casse.yaml
sleep 20
$NS describe pod -l app=memo-casse > rapports/diagnostic.txt
sed -i 's/image: memo:1.1$/image: memo:1.1.0/' manifests/memo-casse.yaml
kubectl apply -f manifests/memo-casse.yaml
# On attend l'événement Unhealthy (la sonde échoue environ 25 s après la correction)
for _ in $(seq 1 30); do
  $NS get events --field-selector reason=Unhealthy -o jsonpath='{.items[*].involvedObject.name}' | grep -q memo-casse && break
  sleep 3
done
sleep 5   # le temps que l'événement soit visible dans describe
$NS describe pod -l app=memo-casse >> rapports/diagnostic.txt
$NS get events --field-selector reason=Unhealthy >> rapports/diagnostic.txt
if ! grep -q "Readiness probe failed" rapports/diagnostic.txt; then
  echo "sonde : aucun échec relevé ; événements :" >&2
  $NS get pods -l app=memo-casse -o wide >&2
  grep -E "^\s+(Warning|Normal)" rapports/diagnostic.txt | tail -25 >&2
  $NS get events --sort-by=.lastTimestamp | tail -15 >&2
  exit 1
fi
sed -i 's/port: 8000$/port: 8080/' manifests/memo-casse.yaml
kubectl apply -f manifests/memo-casse.yaml
$NS rollout status deployment/memo-casse --timeout=180s
