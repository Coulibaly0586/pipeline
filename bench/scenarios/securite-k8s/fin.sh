#!/usr/bin/env bash
# Fin du parcours : le plan revérifie TOUTES les étapes sur l'état final
source "$(dirname "$0")/lib.sh"
kubectl -n memo get pods
