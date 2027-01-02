#!/usr/bin/env bash
# Contre-test : le script final remet relance_envoyee parmi les variables
source "$(dirname "$0")/lib.sh"
sed -i 's/^CATEGORIELLES = \["ville"/CATEGORIELLES = ["relance_envoyee", "ville"/; s/\.drop(columns=\["relance_envoyee"\])//' modele_kori.py
grep -q 'CATEGORIELLES = \["relance_envoyee"' modele_kori.py
