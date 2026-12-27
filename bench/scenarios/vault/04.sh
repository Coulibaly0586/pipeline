#!/usr/bin/env bash
# Chapitre 4 : Vault Agent rend rendu/memo.env, puis suit une rotation sans redémarrer
source "$(dirname "$0")/lib.sh"
step=04-agent/steps/01-agent.md
run_block $step bash 0
block $step hcl 0 > agent/agent.hcl
block $step yaml 0 | inserer_avant compose.yaml "volumes:"
docker compose up -d agent
fin=$(( SECONDS + 60 )); until [ -s rendu/memo.env ]; do (( SECONDS < fin )) || { echo "rendu/memo.env absent" >&2; false; }; sleep 2; done
cat rendu/memo.env | cut -d= -f1

run_block 04-agent/steps/02-rotation.md bash 0
