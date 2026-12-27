#!/usr/bin/env bash
# Retire ce que le cours a créé hors du dossier de travail (seulement ça)
docker rm -f web1 web2 web3 > /dev/null 2>&1 || true
docker image rm memo-serveur > /dev/null 2>&1 || true
rm -rf "$HOME/.config/memo-ansible"
