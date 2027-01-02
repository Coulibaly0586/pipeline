#!/usr/bin/env bash
# Chapitre 4 : commun.py, premier_modele.py, seuil.py, decision.yaml
source "$(dirname "$0")/lib.sh"
E=04-evaluer/steps
cp "$S/nettoyer.py" . && ./py nettoyer.py > /dev/null     # après le contre-test du chapitre 3
block $E/01-premier-modele.md python 0 > commun.py
solution premier_modele.py $E/01-premier-modele.md python 1
block $E/02-seuil.md python 0 > seuil.py
solution decision.yaml $E/02-seuil.md yaml 0
