#!/usr/bin/env bash
# Contre-test : la clé privée n'est plus ignorée par Git : l'étape doit être refusée
source "$(dirname "$0")/lib.sh"
cp .gitignore /tmp/gitignore.avant
: > .gitignore
