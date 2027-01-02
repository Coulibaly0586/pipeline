#!/usr/bin/env bash
# Retire le site du labo (seulement lui)
docker rm -f akwaba > /dev/null 2>&1 || true
docker network rm akwaba_default > /dev/null 2>&1 || true
