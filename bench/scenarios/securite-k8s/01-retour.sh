#!/usr/bin/env bash
# Retour : le namespace de nouveau en restricted, tel que décrit dans namespace.yaml
source "$(dirname "$0")/lib.sh"
kubectl apply -f namespace.yaml
