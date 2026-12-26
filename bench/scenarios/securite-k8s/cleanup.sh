#!/usr/bin/env bash
# Retire ce que le cours a créé : le cluster secu, le cache de Trivy et l'image (seulement ça)
kind delete cluster --name secu > /dev/null 2>&1 || true
docker volume rm trivy-cache > /dev/null 2>&1 || true
docker image rm memo:2.0.0 > /dev/null 2>&1 || true
