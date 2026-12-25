#!/usr/bin/env bash
# Chapitre 3 : Service, CRD Gateway API, Traefik (Helm, valeurs du cours), HTTPRoute
source "$(dirname "$0")/lib.sh"
block 03-services-gateway/steps/01-service.md yaml 0 > manifests/service.yaml
kubectl apply -f manifests/service.yaml
kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.0/standard-install.yaml
block 03-services-gateway/steps/02-gateway.md yaml 0 > traefik-values.yaml
helm repo add traefik https://traefik.github.io/charts
helm repo update
helm install traefik traefik/traefik --version 43.1.0 --namespace traefik --create-namespace -f traefik-values.yaml --wait --timeout 5m
block 03-services-gateway/steps/02-gateway.md yaml 1 > manifests/httproute.yaml
kubectl apply -f manifests/httproute.yaml
if ! attendre_memo; then
  kubectl get gatewayclass,gateway,httproute -A -o wide >&2
  kubectl -n memo describe httproute memo >&2
  exit 1
fi
