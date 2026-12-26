#!/usr/bin/env bash
# Projet final, partie 1 : l'audit de Relais (solution de référence : le cours n'en donne pas)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
rm -rf ~/relais
# Comme la consigne, mais depuis le dépôt rejoué (la consigne le clone depuis main)
cp -r "$BENCH_REPO/projets/devsecops-relais" ~/relais
cd ~/relais && ./init-historique.sh
cp ~/vigie/outils.sh . && mkdir -p rapports semgrep
source ./outils.sh
gitleaks git --redact --no-banner --report-format json --report-path rapports/gitleaks.json . || true
trivy fs --quiet --scanners vuln --format json --output rapports/sca-avant.json requirements.txt
cp "$P/semgrep/regles.yml" semgrep/regles.yml
