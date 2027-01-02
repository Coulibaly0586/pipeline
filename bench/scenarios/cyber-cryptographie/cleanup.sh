#!/usr/bin/env bash
# Retire le site et l'image de l'atelier (seulement eux)
docker rm -f crypto-site > /dev/null 2>&1 || true
docker network rm crypto-akwaba_default > /dev/null 2>&1 || true
docker image rm -f crypto-akwaba > /dev/null 2>&1 || true
