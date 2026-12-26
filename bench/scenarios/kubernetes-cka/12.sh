#!/usr/bin/env bash
# Projet final, partie 3 : PodDisruptionBudget et NetworkPolicy
source "$(dirname "$0")/lib.sh"
cp "$(dirname "$0")/projet/02-production.yaml" manifests/projet/
kubectl apply -f manifests/projet/02-production.yaml
# Comme le suggère la consigne : un drain respecte le PodDisruptionBudget, puis tout revient.
# Le nœud vidé est celui qui ne porte pas le pod nu « sonde » du chapitre 11 (drain le refuserait).
sonde=$(kubectl -n planif get pod sonde -o jsonpath='{.spec.nodeName}' 2> /dev/null || true)
noeud=memo-worker2; [ "$sonde" = memo-worker2 ] && noeud=memo-worker
kubectl drain "$noeud" --ignore-daemonsets --delete-emptydir-data --timeout=4m
kubectl uncordon "$noeud"
# Comme la consigne : les pods ne reviennent pas seuls, un rollout restart les répartit à nouveau
kubectl -n projet rollout restart deployment/memo
kubectl -n projet rollout status deployment/memo --timeout=3m
kubectl -n memo rollout status deployment/memo --timeout=3m
kubectl -n planif rollout status deployment/rapide --timeout=3m
# Le drain a pu déplacer Traefik (la Gateway) : attendre qu'il serve de nouveau la route du projet
kubectl -n traefik rollout status deployment/traefik --timeout=3m
for _ in $(seq 1 40); do
  curl -sf -H 'Host: projet.localhost' http://127.0.0.1:8088/sante > /dev/null && break
  sleep 3
done
attendre_memo
