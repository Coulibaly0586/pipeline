#!/usr/bin/env bash
# Chapitre 5 : un pod qui attend un GPU, puis l'InferenceService validé par le schéma de KServe
source "$(dirname "$0")/lib.sh"
E=05-paysage/steps
mkdir -p paysage
block $E/01-gpu.md yaml 0 > paysage/gpu.yaml
run_block $E/01-gpu.md bash 0
run_block $E/01-gpu.md bash 1
run_block $E/02-kserve.md bash 0
cp "$S/inference.yaml" paysage/inference.yaml
run_block $E/02-kserve.md bash 1
