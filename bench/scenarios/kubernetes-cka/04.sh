#!/usr/bin/env bash
# Chapitre 4 : ConfigMap du cours, Secret créé en ligne de commande, injection dans le Deployment
source "$(dirname "$0")/lib.sh"
block 04-configmaps-secrets/steps/01-config.md yaml 0 > manifests/configmap.yaml
kubectl apply -f manifests/configmap.yaml
$NS create secret generic memo-secret --from-literal=MEMO_API_KEY="$(openssl rand -base64 24)"
block 04-configmaps-secrets/steps/02-injecter.md yaml 0 | python3 "$(dirname "$0")/fusion.py" manifests/deployment.yaml container
kubectl apply -f manifests/deployment.yaml
$NS rollout status deployment/memo --timeout=180s
