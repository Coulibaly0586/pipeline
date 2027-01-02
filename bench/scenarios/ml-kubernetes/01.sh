#!/usr/bin/env bash
# Chapitre 1 : cluster, images, MLflow, un Job d'entraînement et un CronJob
source "$(dirname "$0")/lib.sh"
E=01-entrainer/steps
mkdir -p k8s entrainement charge
cp -r "$BENCH_REPO/projets/ml-kubernetes/api" "$BENCH_REPO/projets/ml-kubernetes/outils" .     # la consigne le récupère depuis main
block $E/01-registre.md yaml 0 > kind.yaml
block $E/01-registre.md yaml 1 > k8s/mlflow.yaml
run_block $E/01-registre.md bash 1
tirer ghcr.io/mlflow/mlflow:v3.19.0
run_block $E/01-registre.md bash 2

block $E/02-job.md yaml 0 > entrainement/job.yaml
run_block $E/02-job.md bash 0
# L'exercice : chaque dimanche à 3 h, jamais deux à la fois
block $E/02-job.md yaml 1 | sed -e 's/schedule: "0 0 1 1 \*" .*/schedule: "0 3 * * 0"/' -e 's/concurrencyPolicy: Allow .*/concurrencyPolicy: Forbid/' > k8s/reentrainement.yaml
run_block $E/02-job.md bash 1
