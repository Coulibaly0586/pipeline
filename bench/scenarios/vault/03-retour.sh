#!/usr/bin/env bash
# Retour à la politique du cours
source "$(dirname "$0")/lib.sh"
./vault policy write memo - < politiques/memo.hcl
