#!/usr/bin/env bash
# Chapitre 6 : version 1.1.0, version introuvable, retour arrière
source "$(dirname "$0")/lib.sh"
docker build -q -t memo:1.1.0 app > /dev/null
kind load docker-image memo:1.1.0 --name memo
$NS set image deployment/memo memo=memo:1.1.0
$NS annotate deployment/memo kubernetes.io/change-cause="Version 1.1.0" --overwrite
$NS rollout status deployment/memo --timeout=180s
mkdir -p rapports
$NS set image deployment/memo memo=memo:9.9.9
$NS annotate deployment/memo kubernetes.io/change-cause="Version 9.9.9 (erreur)" --overwrite
sleep 25
$NS get pods -l app=memo | tee rapports/panne.txt
$NS rollout undo deployment/memo
$NS rollout status deployment/memo --timeout=180s
attendre_memo
