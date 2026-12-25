#!/usr/bin/env bash
# Remet le workflow épinglé après le contre-test
source "$(dirname "$0")/lib.sh"
cp /tmp/ci-epingle.yml .github/workflows/ci.yml
