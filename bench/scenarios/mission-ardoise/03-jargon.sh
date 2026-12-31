#!/usr/bin/env bash
# Contre-test : un message aux écoles plein de jargon technique
source "$(dirname "$0")/lib.sh"
echo "Cause : un segment de WAL manquant a arrêté la recovery de PostgreSQL." >> livrables/message-ecoles.md
