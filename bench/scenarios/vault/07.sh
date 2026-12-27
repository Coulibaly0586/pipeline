#!/usr/bin/env bash
# Projet final, étape 3 : l'application de la Paie se sert de son identité ; l'audit le prouve
source "$(dirname "$0")/lib.sh"
bash -euo pipefail "$(dirname "$0")/projet/preuve.sh"
