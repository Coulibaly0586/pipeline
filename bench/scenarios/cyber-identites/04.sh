#!/usr/bin/env bash
# Chapitre 4 : Keycloak, le flux avec PKCE, la vérification des jetons
source "$(dirname "$0")/lib.sh"
E=04-oidc/steps
run_block $E/01-connexion.md bash 0
solution connexion.py $E/01-connexion.md python 0
run_block $E/01-connexion.md bash 1
run_block $E/02-jeton.md bash 0
solution jeton.py $E/02-jeton.md python 0
run_block $E/02-jeton.md bash 1
