#!/usr/bin/env bash
# Jalon 4 : la 2.2.0 avec le chemin fixé par la production et le garde-fou, puis l'essai du garde-fou
source "$(dirname "$0")/lib.sh"
cp "$S/compose-corrige.yaml" compose.yaml
sed -i 's/^MEMO_VERSION=.*/MEMO_VERSION=2.2.0/' .env
docker compose up -d --build --wait
noter "2.2.0 redéployée, MEMO_DATA_DIR fixé dans compose.yaml, contrôle de santé du volume : $(nb_notes) notes."

# Le même contrôle, sur un Mémo 2.2.0 sans volume : il doit échouer
controle=$(docker compose config --format json | python3 -c "import json, sys; print(json.load(sys.stdin)['services']['memo']['healthcheck']['test'][3])")
docker run -d --name memo-essai --health-cmd "python3 -c \"$controle\"" --health-interval 2s --health-retries 3 lumio-memo:2.2.0
attendre_egal unhealthy 60 docker inspect -f '{{.State.Health.Status}}' memo-essai
docker inspect -f '{{.State.Health.Status}}' memo-essai | tee livrables/essai-garde-fou.txt
docker rm -f memo-essai
noter "Garde-fou essayé : un Mémo 2.2.0 sans volume est unhealthy."
