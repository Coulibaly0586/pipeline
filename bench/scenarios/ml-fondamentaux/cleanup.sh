#!/usr/bin/env bash
# Supprime l'image du cours
docker image rm -f ml-bases 2> /dev/null || true
