#!/usr/bin/env bash
# Retire ce que le cours a créé : le cluster kori, le serveur Git et leurs images (seulement ça)
kind delete cluster --name kori > /dev/null 2>&1 || true
docker rm -f kori-depot > /dev/null 2>&1 || true
docker image rm kori-depot kori-api:1.0.0 kori-outils:1.0.0 > /dev/null 2>&1 || true
