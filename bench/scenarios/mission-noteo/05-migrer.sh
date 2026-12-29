#!/usr/bin/env bash
# Jalon 5, première partie : l'ancien est gelé, ses notes exportées puis importées dans le cluster
source "$(dirname "$0")/lib.sh"
docker compose -f ancien/compose.yaml stop memo
docker compose -f ancien/compose.yaml cp memo:/app/data/notes.json livrables/notes-export.json
pod=$(kubectl "${K[@]}" -n noteo get pod -l app.kubernetes.io/name=memo -o jsonpath='{.items[0].metadata.name}')
kubectl "${K[@]}" cp livrables/notes-export.json "noteo/$pod:/app/data/notes.json" -c memo
curl -s http://127.0.0.1:8095/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)), 'notes sur le cluster')"
