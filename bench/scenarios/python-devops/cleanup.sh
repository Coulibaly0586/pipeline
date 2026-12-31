#!/usr/bin/env bash
# Arrête le Mémo du cours (port 8098) et l'exporteur
pkill -f "app/memo.py" 2> /dev/null || true
pkill -f "exporteur.py" 2> /dev/null || true
