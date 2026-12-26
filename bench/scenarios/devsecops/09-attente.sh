#!/usr/bin/env bash
# Contre-test du projet final : l'audit est fait, mais rien n'est corrigé
source "$(dirname "$0")/lib.sh"
git -C ~/relais status --short
