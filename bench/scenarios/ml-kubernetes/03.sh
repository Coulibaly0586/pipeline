#!/usr/bin/env bash
# Chapitre 3 : metrics-server, le HPA, puis deux minutes de charge
source "$(dirname "$0")/lib.sh"
E=03-charge/steps
run_block $E/01-hpa.md bash 0
block $E/01-hpa.md yaml 0 > k8s/hpa.yaml
"${K[@]}" wait --for=condition=ready pod -l app=kori-api --timeout=2m > /dev/null
for _ in $(seq 30); do "${K[@]}" top pods > /dev/null 2>&1 && break; sleep 5; done
run_block $E/01-hpa.md bash 1
"${K[@]}" wait --for=condition=ScalingActive hpa/kori-api --timeout=3m
"${K[@]}" wait --for=jsonpath='{.status.readyReplicas}'=2 deployment/kori-api --timeout=3m
for _ in $(seq 30); do [ "$("${K[@]}" top pods -l app=kori-api --no-headers 2> /dev/null | wc -l)" -ge 2 ] && break; sleep 5; done
block $E/02-charge.md yaml 0 > charge/charge.yaml
run_block $E/02-charge.md bash 0
