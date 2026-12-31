#!/usr/bin/env bash
# Chapitre 3 : serveur Git en SSH, dépôt poussé, Argo CD, première Application synchronisée
source "$(dirname "$0")/lib.sh"
step=03-argocd/steps/01-depot.md
run_block $step bash 0
block $step dockerfile 0 > depot-git/Dockerfile
run_block $step bash 1
body=$(block $step bash 2)
bash -euo pipefail -c "${body/git push -u origin main/}"     # le push attend que le serveur réponde
attendre_depot
git push -u origin main

# Les images d'Argo CD, tirées d'avance par le nœud kind lui-même (avec des essais) : un registre
# lent ne bloque plus le démarrage d'Argo CD (le banc échouait parfois sur Redis). « kind load »
# ne sait pas importer ces images multi-architectures, d'où crictl pull dans le nœud.
manifeste=$(curl -fsSL --retry 3 https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.6/manifests/install.yaml)
# Le registre public d'AWS limite les téléchargements anonymes : depuis les machines partagées de la
# CI, Redis échouait en erreur 429. public.ecr.aws/docker/library est une copie des images
# officielles de Docker Hub : le banc prend la même image à la source.
manifeste=$(sed 's#public\.ecr\.aws/docker/library/#docker.io/library/#g' <<< "$manifeste")
for image in $(grep -oE 'image: [^ ]+' <<< "$manifeste" | awk '{print $2}' | sort -u); do
  for essai in 1 2 3 4 5 6; do
    docker exec gitops-control-plane crictl pull "$image" > /dev/null && break
    [ "$essai" = 6 ] && { echo "impossible de tirer $image" >&2; exit 1; }
    sleep $((essai * 10))
  done
done
# Le manifeste impose imagePullPolicy: Always (le kubelet retéléchargerait tout) : le banc installe
# une copie identique, à deux différences près : IfNotPresent pour utiliser les images chargées,
# et Redis pris sur Docker Hub (ci-dessus)
sed 's/imagePullPolicy: Always/imagePullPolicy: IfNotPresent/' <<< "$manifeste" > /tmp/argocd-install.yaml
body=$(block 03-argocd/steps/02-installer-argocd.md bash 0)
bash -euo pipefail -c "${body//https:\/\/raw.githubusercontent.com\/argoproj\/argo-cd\/v3.6.6\/manifests\/install.yaml//tmp/argocd-install.yaml}"
run_block 03-argocd/steps/02-installer-argocd.md bash 1

step=03-argocd/steps/03-application.md
mkdir -p argocd
block $step yaml 0 > argocd/memo-staging.yaml
kubectl apply -f argocd/memo-staging.yaml
attendre_egal "OutOfSync Missing" 180 etat_app memo-staging
kubectl -n argocd patch application memo-staging --type merge -p '{"operation": {"initiatedBy": {"username": "eleve"}, "sync": {"revision": "main", "syncOptions": ["CreateNamespace=true"]}}}'
attendre_egal "Synced Healthy" 300 etat_app memo-staging
attendre http://127.0.0.1:8091/sante '"ok"'
git add argocd && git commit -qm "Argo CD : l'Application de staging" && git push -q
