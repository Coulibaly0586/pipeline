#!/usr/bin/env bash
# Chapitre 3 : Kyverno, deux politiques en Enforce, une en Audit, puis la correction
source "$(dirname "$0")/lib.sh"
run_block 03-kyverno/steps/01-enforce.md bash 0
block 03-kyverno/steps/01-enforce.md yaml 0 > politiques.yaml
kubectl apply -f politiques.yaml
attendre_egal True 180 politique_prete interdire-latest
attendre_egal True 180 politique_prete exiger-limites

block 03-kyverno/steps/02-audit.md yaml 0 > equipe.yaml
kubectl apply -f equipe.yaml
attendre_egal True 180 politique_prete exiger-equipe
kubectl annotate deployment memo -n memo banc/rescan="$(date +%s)" --overwrite   # provoque une évaluation
attendre_egal "1 1" 240 rapport exiger-equipe                                    # l'écart est signalé, rien n'est bloqué
block 03-kyverno/steps/02-audit.md yaml 1 | inserer_apres memo.yaml "    app.kubernetes.io/name: memo"
kubectl apply -f memo.yaml
attendre_egal "1 0" 240 rapport exiger-equipe
