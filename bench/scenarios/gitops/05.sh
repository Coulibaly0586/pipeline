#!/usr/bin/env bash
# Chapitre 5 : la production, la promotion de la 2.1.0, puis le retour arrière par git revert
source "$(dirname "$0")/lib.sh"
block 05-environnements/steps/01-production.md yaml 0 > argocd/memo-prod.yaml
kubectl apply -f argocd/memo-prod.yaml
git add argocd && git commit -qm "Argo CD : l'Application de production" && git push -q
deployer memo-prod
attendre_egal 2 180 kubectl -n memo-prod get deployment memo-prod -o jsonpath='{.status.readyReplicas}'
attendre http://127.0.0.1:8092/sante '"ok"'

step=05-environnements/steps/02-promotion.md
block $step yaml 0 >> charts/memo/values-staging.yaml
git commit -qam "Staging : version 2.1.0" && git push -q
deployer memo-staging
attendre http://127.0.0.1:8091/sante '"version": "2.1.0"'

block $step yaml 1 >> charts/memo/values-prod.yaml
git commit -qam "Production : version 2.1.0" && git push -q
deployer memo-prod
attendre http://127.0.0.1:8092/sante '"version": "2.1.0"'

git revert --no-edit HEAD > /dev/null
git push -q
deployer memo-prod
attendre http://127.0.0.1:8092/sante '"version": "2.0.0"' 240
deployer memo-staging                       # la staging suit aussi le dernier commit
