#!/usr/bin/env bash
# Retire ce que la mission a créé : les projets Compose ardoise et essai, et leurs volumes (seulement ça)
docker compose -p essai down -v > /dev/null 2>&1 || true
docker compose down -v > /dev/null 2>&1 || true
rm -f /tmp/ardoise-LISEZMOI.txt
