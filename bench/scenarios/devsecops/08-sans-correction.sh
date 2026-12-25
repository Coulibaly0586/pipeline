#!/usr/bin/env bash
# Contre-test : la faille réintroduite reste en place, l'étape « script » DOIT être refusée
source "$(dirname "$0")/lib.sh"
sed -i 's/yaml.safe_load(contenu)/yaml.load(contenu, Loader=yaml.Loader)/' app.py
