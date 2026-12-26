#!/usr/bin/env bash
# Chapitre 4 : le site nginx en template, rechargé par des handlers ; server_tokens off
source "$(dirname "$0")/lib.sh"
step=04-handlers/steps/01-site-nginx.md
block $step nginx 0 > templates/memo-nginx.conf.j2
block $step yaml 0 | append_task site.yml
block $step yaml 1 | append_task site.yml
out=$(ansible-playbook site.yml); grep -q "RUNNING HANDLER" <<< "$out"

block 04-handlers/steps/02-une-modification.md nginx 0 | insert_after "    index index.html;" templates/memo-nginx.conf.j2
out=$(ansible-playbook site.yml); grep -q "RUNNING HANDLER" <<< "$out"
idempotent
