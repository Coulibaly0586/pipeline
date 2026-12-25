#!/usr/bin/env bash
# Chapitre 2, étape 2 (fin) : retour à l'état décrit par le code
source "$(dirname "$0")/lib.sh"
terraform apply -auto-approve -input=false
attendre http://127.0.0.1:8090/sante
