#!/usr/bin/env bash
# Chapitre 9 : label, nodeSelector, toleration du plan de contrôle, puis drain et uncordon
source "$(dirname "$0")/lib.sh"
s=09-ordonnancement/steps
run_block $s/01-placer.md bash 0
block $s/01-placer.md yaml 0 > manifests/planif.yaml
run_block $s/01-placer.md bash 1
run_block $s/02-maintenance.md bash 0
run_block $s/02-maintenance.md bash 1
run_block $s/02-maintenance.md bash 2
