#!/usr/bin/env bash
# Contre-test : une tâche sans nom ni module au nom complet : ansible-lint doit faire refuser l'étape
source "$(dirname "$0")/lib.sh"
cp roles/memo/tasks/main.yml /tmp/memo-tasks.avant
printf '%s\n' "- command: echo bonjour" | append_task roles/memo/tasks/main.yml
