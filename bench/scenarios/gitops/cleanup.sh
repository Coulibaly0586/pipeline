#!/usr/bin/env bash
# Retire ce que le cours a créé : le cluster gitops, le serveur Git et leurs images (seulement ça)
kind delete cluster --name gitops > /dev/null 2>&1 || true
docker rm -f depot-git > /dev/null 2>&1 || true
docker image rm depot-git memo:2.0.0 > /dev/null 2>&1 || true
