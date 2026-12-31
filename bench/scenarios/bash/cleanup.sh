#!/usr/bin/env bash
# Arrête le Mémo du cours (port 8097) et retire le lien de memo-ops
pkill -f "app/memo.py" 2> /dev/null || true
rm -f ~/.local/bin/memo-ops /tmp/memo-sauvegarde.lock
