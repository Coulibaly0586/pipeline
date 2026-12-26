#!/usr/bin/env bash
# Chapitre 4 : synchronisation automatique, déploiement par commit, dérive annulée, orphelin supprimé
source "$(dirname "$0")/lib.sh"
step=04-synchronisation/steps/01-automatique.md
politique="$(block $step yaml 0)" python3 - <<'PY'
import os
text = open("argocd/memo-staging.yaml", encoding="utf-8").read()
i = text.index("  syncPolicy:")
open("argocd/memo-staging.yaml", "w", encoding="utf-8").write(text[:i] + os.environ["politique"] + "\n")
PY
kubectl apply -f argocd/memo-staging.yaml
git commit -qam "Argo CD : synchronisation automatique de la staging" && git push -q
block $step yaml 1 > charts/memo/values-staging.yaml
git commit -qam "Staging : deux réplicas" && git push -q
deployer memo-staging
attendre_egal 2 180 kubectl -n memo-staging get deployment memo-staging -o jsonpath='{.status.readyReplicas}'

kubectl -n memo-staging scale deployment memo-staging --replicas=5
attendre_egal 2 120 kubectl -n memo-staging get deployment memo-staging -o jsonpath='{.spec.replicas}'

step=04-synchronisation/steps/02-derive.md
block $step yaml 0 > charts/memo/templates/annonce.yaml
git add charts && git commit -qm "Chart : une ConfigMap d'annonce" && git push -q
deployer memo-staging
kubectl -n memo-staging get configmap memo-staging-annonce
git rm -q charts/memo/templates/annonce.yaml
git commit -qm "Chart : retrait de la ConfigMap d'annonce" && git push -q
deployer memo-staging
attendre_egal "" 120 kubectl -n memo-staging get configmap memo-staging-annonce --ignore-not-found -o name
