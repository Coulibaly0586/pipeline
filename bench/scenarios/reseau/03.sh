#!/usr/bin/env bash
# Chapitre 3 : qui écoute (ss dans l'espace réseau de Mémo), ouvert ou fermé, puis une capture
source "$(dirname "$0")/lib.sh"
run_block 03-tcp/steps/01-ports.md bash 0
{
  docker compose exec -T outils nc -zv -w 3 10.10.1.10 80
  docker compose exec -T outils nc -zv -w 3 10.10.1.10 81 || true
} 2>&1 | tee ports.txt

run_block 03-tcp/steps/02-capture.md bash 0
