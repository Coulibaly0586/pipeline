#!/usr/bin/env bash
# Fin de la mission : le plan revérifie TOUS les jalons sur l'état final
source "$(dirname "$0")/lib.sh"
kubectl "${K[@]}" -n noteo get pods,pvc,svc
