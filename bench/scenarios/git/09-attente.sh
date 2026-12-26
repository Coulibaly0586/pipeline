#!/usr/bin/env bash
# Contre-test du projet final : rien de plus que la partie 1 (Camille n'a rien publié, pas de fusion)
source "$(dirname "$0")/lib.sh"
git status --short
