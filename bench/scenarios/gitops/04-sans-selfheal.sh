#!/usr/bin/env bash
# Contre-test : selfHeal désactivé, une modification manuelle reste en place : l'étape doit être refusée
source "$(dirname "$0")/lib.sh"
kubectl -n argocd patch application memo-staging --type merge -p '{"spec": {"syncPolicy": {"automated": {"selfHeal": false}}}}'
kubectl -n memo-staging scale deployment memo-staging --replicas=5
sleep 20
[ "$(kubectl -n memo-staging get deployment memo-staging -o jsonpath='{.spec.replicas}')" = "5" ]
