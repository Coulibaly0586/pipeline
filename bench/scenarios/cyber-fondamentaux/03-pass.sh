#!/usr/bin/env bash
# Contre-test : se fier aux seuls contrôles techniques, tout message « pass » est jugé légitime (à refuser)
source "$(dirname "$0")/lib.sh"
mkdir -p analyse
sed -E 's/^([23]),hameconnage/\1,legitime/' "$S/courriels.csv" > analyse/courriels.csv
