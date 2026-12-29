#!/usr/bin/env bash
# Jalon 2 : les outils, le cluster noteo (deux nœuds, port 8095), l'image chargée
source "$(dirname "$0")/lib.sh"
run_block 02-cluster/steps/01-cluster.md bash 0      # les versions fixées du cours, pas celles de la machine
cp "$S/kind.yaml" kind.yaml
kind create cluster --config kind.yaml --wait 120s
kubectl --context kind-noteo wait --for=condition=Ready nodes --all --timeout=3m   # --wait ne couvre que le plan de contrôle
docker build -q -t memo:2.0.0 ancien/app
kind load docker-image memo:2.0.0 --name noteo
