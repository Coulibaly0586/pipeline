#!/usr/bin/env bash
# Chapitre 3 : rapports SCA, requirements.txt corrigé (du cours), barrière
source "$(dirname "$0")/lib.sh"
trivy fs --scanners vuln requirements.txt > rapports/sca-avant.txt
trivy fs --scanners vuln --format json --output rapports/sca-avant.json requirements.txt
block 03-dependances-sca/steps/02-corriger.md "" 0 > requirements.txt
trivy fs --quiet --scanners vuln --severity HIGH,CRITICAL --exit-code 1 requirements.txt
git commit -q -am "Monte PyYAML et requests vers des versions corrigées"
