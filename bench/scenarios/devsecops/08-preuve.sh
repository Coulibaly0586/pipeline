#!/usr/bin/env bash
# Chapitre 8, étape 2 : une faille réintroduite doit faire échouer le pipeline
source "$(dirname "$0")/lib.sh"
sed -i 's/yaml.safe_load(contenu)/yaml.load(contenu, Loader=yaml.Loader)/' app.py
if ./securite.sh | tee rapports/preuve-echec.txt; then
  echo "le pipeline aurait dû échouer" >&2; exit 1
fi
git checkout -- app.py
./securite.sh
