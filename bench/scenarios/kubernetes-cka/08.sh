#!/usr/bin/env bash
# Chapitre 8 : le manifeste cassé du cours, diagnostic, deux corrections
source "$(dirname "$0")/lib.sh"
block 08-depanner/steps/01-panne.md yaml 0 > manifests/memo-casse.yaml
kubectl apply -f manifests/memo-casse.yaml
sleep 20
$NS describe pod -l app=memo-casse > rapports/diagnostic.txt
sed -i 's/image: memo:1.1$/image: memo:1.1.0/' manifests/memo-casse.yaml
kubectl apply -f manifests/memo-casse.yaml
sleep 30
$NS describe pod -l app=memo-casse >> rapports/diagnostic.txt
sed -i 's/port: 8000$/port: 8080/' manifests/memo-casse.yaml
kubectl apply -f manifests/memo-casse.yaml
$NS rollout status deployment/memo-casse --timeout=180s
