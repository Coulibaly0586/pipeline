#!/usr/bin/env bash
# Projet final : le code de la recette (solution de référence), initialisé sur son propre schéma
source "$(dirname "$0")/lib.sh"
mkdir -p recette
cp "$(dirname "$0")"/projet/{main.tf,variables.tf,outputs.tf,nginx.conf.tftpl} recette/
cd recette
source ../backend.env
terraform init -input=false > /dev/null
