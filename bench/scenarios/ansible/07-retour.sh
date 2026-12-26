#!/usr/bin/env bash
# Retour : la tâche fautive retirée
source "$(dirname "$0")/lib.sh"
mv /tmp/memo-tasks.avant roles/memo/tasks/main.yml
ansible-lint --offline
