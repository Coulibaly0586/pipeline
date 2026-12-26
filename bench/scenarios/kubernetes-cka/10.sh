#!/usr/bin/env bash
# Chapitre 10 : instantané d'etcd, accident, restauration sur un nouveau dossier
source "$(dirname "$0")/lib.sh"
s=10-etcd/steps
for i in 0 1 2 3; do run_block $s/01-sauvegarder.md bash $i; done
run_block $s/02-restaurer.md bash 0
run_block $s/02-restaurer.md bash 1
run_block $s/02-restaurer.md bash 2
timeout 300 bash -c "$(block $s/02-restaurer.md bash 3)"
kubectl wait --for=condition=Ready nodes --all --timeout=180s
attendre_memo
