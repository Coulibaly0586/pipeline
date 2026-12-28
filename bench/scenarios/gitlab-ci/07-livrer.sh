#!/usr/bin/env bash
# Projet final, étape 2 : l'image et la recette de stats, depuis main
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cp "$P/stats-ci.yml" stats/.gitlab-ci.yml
git -C stats commit -q -am "stats : image et recette"
git -C stats push -q
attendre_pipeline "$(git -C stats rev-parse HEAD)" success main stats
