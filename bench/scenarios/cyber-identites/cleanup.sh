#!/usr/bin/env bash
# Retire le laboratoire d'identités et ses images (seulement eux)
docker rm -f identites-keycloak identites-api identites-decision identites-proxy identites-bastion > /dev/null 2>&1 || true
docker network rm identites_default > /dev/null 2>&1 || true
docker image rm -f identites-akwaba identites-bastion > /dev/null 2>&1 || true
