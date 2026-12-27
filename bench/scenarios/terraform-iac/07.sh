#!/usr/bin/env bash
# Projet final : la recette appliquée
source "$(dirname "$0")/lib.sh"
cd recette
source ../backend.env
terraform apply -auto-approve -input=false > /dev/null
for _ in $(seq 1 30); do
  curl -sf http://127.0.0.1:8091/alpha/sante > /dev/null && curl -sf http://127.0.0.1:8091/beta/sante > /dev/null && break
  sleep 2
done
