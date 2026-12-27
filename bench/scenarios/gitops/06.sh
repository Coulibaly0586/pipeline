#!/usr/bin/env bash
# Projet final, partie 3 : gamma arrive et beta part, uniquement par des commits
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cp "$P/gamma.yaml" equipes/
git add equipes && git commit -qm "Arrivée de l'équipe gamma" && git push -q
git rm -q equipes/beta.yaml && git commit -qm "Départ de l'équipe beta" && git push -q
absente() { kubectl -n argocd get application memo-beta --ignore-not-found -o name | wc -l | tr -d ' '; }
attendre_egal "Synced Healthy" 300 etat_app memo-gamma
attendre_egal 0 300 absente
attendre_egal 0 180 bash -c "kubectl -n memo-beta get deployment,service --ignore-not-found -o name 2> /dev/null | wc -l | tr -d ' '"
# Les commits des équipes ont fait avancer main : staging et production suivent (vérifiés à la fin)
deployer memo-staging
deployer memo-prod
