#!/usr/bin/env bash
# Chapitre 11, étape 2 (première moitié) : le scheduler cassé, le pod sonde Pending, la trace
source "$(dirname "$0")/lib.sh"
s=11-depanner-cluster/steps/02-scheduler.md
run_block $s bash 0
# Comme l'élève : attendre que le pod du scheduler soit en erreur avant de relever l'état
for _ in $(seq 1 40); do
  kubectl -n kube-system get pods -l component=kube-scheduler --no-headers 2> /dev/null     | grep -qE "Error|CrashLoopBackOff|RunContainerError|StartError|CreateContainerError" && break
  sleep 3
done
run_block $s bash 1
