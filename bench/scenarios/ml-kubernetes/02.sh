#!/usr/bin/env bash
# Chapitre 2 : l'API et son init container, puis le remplacement des pods sous trafic
source "$(dirname "$0")/lib.sh"
E=02-servir/steps
block $E/01-api.md yaml 0 > k8s/api.yaml
run_block $E/01-api.md bash 0
block $E/02-sans-coupure.md yaml 0 > charge/sans-coupure.yaml
run_block $E/02-sans-coupure.md bash 0
cp "$S/pdb.yaml" k8s/pdb.yaml && kubectl apply -f k8s/pdb.yaml
"${K[@]}" wait --for=jsonpath='{.status.currentHealthy}'=2 pdb/kori-api --timeout=60s
