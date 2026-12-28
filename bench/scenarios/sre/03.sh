#!/usr/bin/env bash
# Chapitre 3 : une fiche par alerte, puis une panne dont la notification porte sa fiche
source "$(dirname "$0")/lib.sh"
step=03-runbooks/steps/01-fiches.md
mkdir -p runbooks
block $step markdown 0 > runbooks/memo-erreurs.md
block $step markdown 1 > runbooks/memo-injoignable.md
block $step markdown 2 > runbooks/memo-lent.md
block $step yaml 0 > prometheus/alertes.yml
run_block $step bash 1
attendre_cmd 90 sh -c "curl -s http://127.0.0.1:9090/api/v1/rules | grep -q runbook_url"

n=$(compte_notif MemoErreurs firing)
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos > /dev/null
attendre_notif MemoErreurs firing "$n"
n=$(compte_notif MemoErreurs resolved)
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos > /dev/null
attendre_notif MemoErreurs resolved "$n" 240
