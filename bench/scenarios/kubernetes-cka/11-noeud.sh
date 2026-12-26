#!/usr/bin/env bash
# Chapitre 11, étape 1 : kubelet arrêté sur memo-worker2, diagnostic, redémarrage
source "$(dirname "$0")/lib.sh"
s=11-depanner-cluster/steps/01-noeud.md
for i in 0 1 2; do run_block $s bash $i; done
