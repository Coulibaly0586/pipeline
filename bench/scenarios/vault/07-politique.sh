#!/usr/bin/env bash
# Projet final, étape 1 : secret et politique de la Paie (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
mkdir -p politiques && cp "$P/paie.hcl" politiques/paie.hcl
bash -euo pipefail "$P/politique.sh"
