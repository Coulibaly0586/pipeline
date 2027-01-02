#!/usr/bin/env bash
# Chapitre 4, étape 3 : le modèle équilibré est retiré par son canari, puis le manifeste revient à la version 2
source "$(dirname "$0")/lib.sh"
version 3 && kubectl apply -f k8s/api.yaml
phase Degraded 3
version 2 && kubectl apply -f k8s/api.yaml
phase Healthy 2
