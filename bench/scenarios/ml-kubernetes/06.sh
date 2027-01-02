#!/usr/bin/env bash
# Projet final, étapes 1 et 2 : Git, Argo CD, puis la version 4 livrée par un commit
source "$(dirname "$0")/lib.sh"
E=06-projet-final/steps
run_block $E/01-gitops.md bash 0
block $E/01-gitops.md dockerfile 0 > depot-git/Dockerfile
run_block $E/01-gitops.md bash 1
# Les images d'Argo CD d'avance ; Redis vient de Docker Hub, car le registre public d'AWS limite les
# machines partagées de la CI (erreur 429). Le reste du manifeste est celui du cours.
curl -fsSL --retry 3 https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.6/manifests/core-install.yaml \
  | sed -e 's#public\.ecr\.aws/docker/library/#docker.io/library/#g' -e 's/imagePullPolicy: Always/imagePullPolicy: IfNotPresent/' > argocd-core.yaml
# shellcheck disable=SC2046
tirer $(grep -oE 'image: [^ ]+' argocd-core.yaml | awk '{print $2}' | sort -u)
body=$(block $E/01-gitops.md bash 2)
bash -euo pipefail -c "${body//https:\/\/raw.githubusercontent.com\/argoproj\/argo-cd\/v3.6.6\/manifests\/core-install.yaml/argocd-core.yaml}"
rm argocd-core.yaml
cp "$P/kori.yaml" argocd/kori.yaml
for _ in $(seq 30); do git ls-remote origin > /dev/null 2>&1 && break; sleep 2; done
git add . && git commit -qm "Kori : les manifestes du cluster" && git push -q -u origin main
kubectl apply -f argocd/kori.yaml
synchroniser && application_saine

entrainer "--donnees, donnees/prets_v2.csv, --graine, \"7\""
version 4 && git commit -qam "Livrer le modèle v4 : réentraîné avec la saison sèche, graine 7" && git push -q
synchroniser
phase Healthy 4
application_saine
