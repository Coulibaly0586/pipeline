#!/usr/bin/env bash
# Chapitre 31 : un volume avec des options du driver local
source "$(dirname "$0")/lib.sh"

docker volume create --driver local \
  --opt type=tmpfs --opt device=tmpfs --opt o=size=50m test_tmpfs >/dev/null
