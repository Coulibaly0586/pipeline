#!/usr/bin/env bash
# Chapitre 7 : Prefect, les flux planifiés, la surveillance qui déclenche le réentraînement
source "$(dirname "$0")/lib.sh"
E=07-orchestrer/steps
cp "$S/valider.py" entrainement/valider.py                    # après le contre-test
mkdir -p orchestration
block $E/01-flux.md dockerfile 0 > orchestration/Dockerfile
cp "$S/flux.py" orchestration/flux.py                          # avec l'exercice (la surveillance) fait
contient orchestration/flux.py $E/01-flux.md python 0
cp "$S/compose-echelle.yaml" compose.yaml
contient compose.yaml $E/01-flux.md yaml 0
docker compose up -d --build --wait
deploiements() { curl -s -X POST http://127.0.0.1:4200/api/deployments/filter -H 'Content-Type: application/json' -d '{}' | grep -q '"lundi"'; }
attendre_cmd 90 deploiements
docker compose exec -T orchestrateur prefect deployment run notation-nocturne/nuit --watch > /dev/null
docker compose exec -T orchestrateur prefect deployment run surveillance-hebdomadaire/lundi --watch > /dev/null
