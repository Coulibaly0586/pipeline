#!/usr/bin/env bash
# Chapitre 1 : outils (commandes du cours, sommes de contrôle comprises) et cluster kind
source "$(dirname "$0")/lib.sh"
run_block 01-architecture-cluster/steps/01-outils.md bash 0
block 01-architecture-cluster/steps/02-cluster.md yaml 0 > kind.yaml
kind create cluster --config kind.yaml --wait 120s
kubectl wait --for=condition=Ready nodes --all --timeout=180s
