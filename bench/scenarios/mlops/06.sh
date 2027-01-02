#!/usr/bin/env bash
# Chapitre 6 : DVC (les données versionnées dans ~/kori-stockage), le schéma pandera, le pipeline dvc.yaml
source "$(dirname "$0")/lib.sh"
E=06-donnees/steps
block $E/01-versionner.md text 0 >> entrainement/requirements.txt
# Le service entrainement : USER, et le stockage monté sur /stockage
python3 - <<'PY'
texte = open("compose.yaml", encoding="utf-8").read()
avant = "      MLFLOW_TRACKING_URI: http://mlflow:5000\n    volumes:\n      - .:/travail\n    depends_on:"
assert texte.count(avant) == 1, "service entrainement inattendu"
texte = texte.replace(avant, "      MLFLOW_TRACKING_URI: http://mlflow:5000\n      USER: kori                          # DVC veut un nom d'utilisateur ; ton UID n'a pas de compte dans l'image\n    volumes:\n      - .:/travail\n      - ../kori-stockage:/stockage        # le stockage des données versionnées (le « remote » DVC)\n    depends_on:")
open("compose.yaml", "w", encoding="utf-8").write(texte)
PY
contient compose.yaml $E/01-versionner.md yaml 0
mkdir -p ../kori-stockage
docker compose build -q entrainement > /dev/null
d() { docker compose run --rm -T --no-deps entrainement dvc "$@"; }
d init -q || test -f .dvc/config       # sous Windows, dvc init échoue à son étape Git (propriétaire du montage), après avoir tout créé
d remote add -d stockage /stockage
git rm -r -q --cached donnees 2> /dev/null || true
d add -q donnees/prets.csv donnees/evaluation.csv donnees/evaluation_recente.csv donnees/saison_seche_etiquetee.csv
d push -q
git add .dvc .dvcignore donnees/*.dvc donnees/.gitignore
# Perdre les données, cache compris, puis les retrouver
rm donnees/prets.csv && rm -rf .dvc/cache
d pull -q
sha256sum -c --quiet donnees/SHA256SUMS
# Le schéma (avec l'exercice : le plafond de revenu), puis le pipeline
cp "$S/valider.py" entrainement/valider.py
contient entrainement/valider.py $E/02-valider.md python 0
cp "$S/dvc.yaml" dvc.yaml
contient dvc.yaml $E/02-valider.md yaml 0
docker compose run --rm -T entrainement dvc repro -q
d push -q
