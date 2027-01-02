#!/usr/bin/env bash
# Chapitre 4, étapes 1 et 2 : Argo Rollouts, Prometheus, le trafic, puis la version 2 livrée par un canari
source "$(dirname "$0")/lib.sh"
E=04-canari/steps
run_block $E/01-rollout.md bash 0
tirer prom/prometheus:v3.17.0
block $E/01-rollout.md yaml 0 > k8s/prometheus.yaml
block $E/01-rollout.md yaml 1 > k8s/trafic.yaml
block $E/01-rollout.md yaml 2 > k8s/rollout.yaml
run_block $E/01-rollout.md bash 1
phase Healthy 1
"${K[@]}" wait --for=jsonpath='{.spec.replicas}'=0 deployment/kori-api --timeout=2m
# L'exercice : la latence, seconde mesure de l'analyse (le fichier se termine par la liste des mesures)
cat "$S/latence.yaml" >> k8s/rollout.yaml
kubectl apply -f k8s/rollout.yaml
sleep 30                                             # une minute de trafic mesurée avant de juger
version 2 && kubectl apply -f k8s/api.yaml
phase Healthy 2
