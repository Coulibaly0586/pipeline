#!/usr/bin/env bash
# Chapitre 5 : surapprentissage.py (avec la colonne écart), validation.py
source "$(dirname "$0")/lib.sh"
E=05-generaliser/steps
block $E/01-surapprentissage.md python 0 \
  | sed 's|{auc_test:8.3f}")|{auc_test:8.3f}  {auc_entrainement - auc_test:6.3f}")|' > surapprentissage.py
grep -q 'auc_entrainement - auc_test' surapprentissage.py
solution validation.py $E/02-validation-croisee.md python 0
