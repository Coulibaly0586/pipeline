#!/usr/bin/env bash
# Jalon 2 : la base reconstruite depuis la sauvegarde de base et les WAL, vérifiée, avec un nouveau mot de passe
source "$(dirname "$0")/lib.sh"
docker compose down -v > /dev/null 2>&1 || true      # les contre-tests ont laissé un volume
step=02-reconstruire/steps/01-instance.md
block $step yaml 0 > compose.yaml
run_block $step bash 0
for _ in $(seq 60); do [ "$(q 'SELECT pg_is_in_recovery()' 2> /dev/null)" = f ] && break; sleep 2; done
echo "- $(date +%H:%M) Base reconstruite : $(q 'SELECT count(*) FROM notes') notes." >> livrables/main-courante.md

step=02-reconstruire/steps/02-verifier.md
run_block $step bash 0
run_block $step bash 1
