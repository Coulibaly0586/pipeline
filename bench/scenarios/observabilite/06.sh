#!/usr/bin/env bash
# Chapitre 6 : le SLI, le budget d'erreur, les alertes de burn rate et leurs tests
source "$(dirname "$0")/lib.sh"
step=06-slo/steps/01-budget.md
block $step yaml 0 > prometheus/slo.yml
block $step yaml 1 | remplacer prometheus/prometheus.yml "$(sed -n '/^rule_files:/,/^$/p' prometheus/prometheus.yml | sed '$d')"
docker compose exec -T prometheus promtool check rules /etc/prometheus/slo.yml
docker compose restart prometheus
attendre http://127.0.0.1:9090/api/v1/rules "memo:slo:budget_restant" 120
attendre_valeur prometheus 'count(memo:slo:budget_restant)'

step=06-slo/steps/02-burn-rate.md
block $step yaml 0 >> prometheus/slo.yml
block $step yaml 1 > prometheus/slo.test.yml
docker compose exec -T -w /etc/prometheus prometheus promtool test rules slo.test.yml
docker compose restart prometheus
attendre http://127.0.0.1:9090/api/v1/rules "MemoBudgetBruleLentement" 120
