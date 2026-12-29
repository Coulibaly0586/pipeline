#!/usr/bin/env bash
# Retire ce que la mission a créé : le cluster noteo, le serveur Git interne, l'ancien Mémo et leurs images
kind delete cluster --name noteo > /dev/null 2>&1 || true
docker rm -f noteo-git > /dev/null 2>&1 || true
docker compose -f ancien/compose.yaml down -v > /dev/null 2>&1 || true
docker image rm noteo-git memo:2.0.0 ancien-memo > /dev/null 2>&1 || true
