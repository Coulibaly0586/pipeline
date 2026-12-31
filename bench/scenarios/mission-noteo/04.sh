#!/usr/bin/env bash
# Jalon 4 : le serveur Git interne, le dépôt poussé, la recette retirée, Argo CD aux commandes
source "$(dirname "$0")/lib.sh"
run_block 04-gitops/steps/01-depot.md bash 0

git -C depot init -q -b main
git -C depot config core.sshCommand "ssh -i $HOME/noteo/outils/cle -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null"
git -C depot remote add origin ssh://git@127.0.0.1:2223/srv/git/noteo.git
git -C depot add . && git -C depot commit -qm "Mémo : le chart, validé en recette"
attendre_egal 0 60 sh -c "git -C depot ls-remote origin > /dev/null 2>&1; echo \$?"
git -C depot push -q -u origin main

helm uninstall memo -n noteo --kube-context kind-noteo --wait

# Les images d'Argo CD, tirées d'avance par le nœud de travail (où tournent ses pods), avec des essais,
# puis le manifeste installé en IfNotPresent (même méthode que le banc GitOps)
manifeste=$(curl -fsSL --retry 3 https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.6/manifests/install.yaml)
# Le registre public d'AWS limite les téléchargements anonymes : depuis les machines partagées de la
# CI, Redis échouait en erreur 429. public.ecr.aws/docker/library est une copie des images
# officielles de Docker Hub : le banc prend la même image à la source.
manifeste=$(sed 's#public\.ecr\.aws/docker/library/#docker.io/library/#g' <<< "$manifeste")
for image in $(grep -oE 'image: [^ ]+' <<< "$manifeste" | awk '{print $2}' | sort -u); do
  for essai in 1 2 3 4 5 6; do
    docker exec noteo-worker crictl pull "$image" > /dev/null && break
    [ "$essai" = 6 ] && { echo "impossible de tirer $image" >&2; exit 1; }
    sleep $((essai * 10))
  done
done
sed 's/imagePullPolicy: Always/imagePullPolicy: IfNotPresent/' <<< "$manifeste" > /tmp/argocd-install.yaml
kubectl "${K[@]}" create namespace argocd
kubectl "${K[@]}" apply -n argocd --server-side --force-conflicts -f /tmp/argocd-install.yaml > /dev/null
kubectl "${K[@]}" -n argocd wait --for=condition=Available deployment --all --timeout=10m
kubectl "${K[@]}" -n argocd create secret generic depot-noteo \
  --from-literal=type=git --from-literal=url=ssh://git@noteo-git/srv/git/noteo.git \
  --from-literal=insecure=true --from-file=sshPrivateKey=outils/cle
kubectl "${K[@]}" -n argocd label secret depot-noteo argocd.argoproj.io/secret-type=repository

mkdir -p depot/argocd && cp "$S/argocd-memo.yaml" depot/argocd/memo.yaml
git -C depot add argocd && git -C depot commit -qm "Argo CD : l'Application memo" && git -C depot push -q
kubectl "${K[@]}" apply -f depot/argocd/memo.yaml
attendre_egal "Synced Healthy" 400 etat_app
attendre http://127.0.0.1:8095/sante '"ok"'
