#!/usr/bin/env bash
# Contre-test : le nettoyage garde relance_envoyee, la fuite reste dans les données du modèle
source "$(dirname "$0")/lib.sh"
sed -i '/drop(columns=\["relance_envoyee"\])/d' nettoyer.py
! grep -q relance_envoyee nettoyer.py
./py nettoyer.py > /dev/null
