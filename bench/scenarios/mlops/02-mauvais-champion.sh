#!/usr/bin/env bash
# Contre-test : le champion n'est pas le meilleur des deux
source "$(dirname "$0")/lib.sh"
poser_alias champion "$(version_de logistique donnees/prets.csv)"
