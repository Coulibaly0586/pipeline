#!/usr/bin/env bash
# Chapitre 3 : Kyverno, deux politiques en Deny, une en Audit, puis la correction
source "$(dirname "$0")/lib.sh"
run_block 03-kyverno/steps/01-enforce.md bash 0
block 03-kyverno/steps/01-enforce.md yaml 0 > politiques.yaml
for _ in $(seq 1 24); do kubectl apply -f politiques.yaml && break; sleep 5; done   # comme la consigne : le webhook démarre
politique_prete interdire-latest > /dev/null
attendre_egal true 180 politique_prete interdire-latest
attendre_egal true 180 politique_prete exiger-limites

block 03-kyverno/steps/02-audit.md yaml 0 > equipe.yaml
kubectl apply -f equipe.yaml
attendre_egal true 180 politique_prete exiger-equipe
kubectl annotate deployment memo -n memo banc/rescan="$(date +%s)" --overwrite   # provoque une évaluation
attendre_egal "1 1" 240 rapport exiger-equipe                                    # l'écart est signalé, rien n'est bloqué
block 03-kyverno/steps/02-audit.md yaml 1 | inserer_apres memo.yaml "    app.kubernetes.io/name: memo"
kubectl apply -f memo.yaml
attendre_egal "1 0" 240 rapport exiger-equipe
