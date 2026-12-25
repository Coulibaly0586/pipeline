#!/usr/bin/env bash
# Module 2 : le code de départ + les fichiers Docker écrits par l'élève (chapitres 10, 13, 14)
source "$(dirname "$0")/lib.sh"

cp -r "$BENCH_REPO/projets/nourri-depart/." .
cp "$BENCH_FILES/next.config.mjs" nextjs/next.config.mjs
cp "$BENCH_FILES/nextjs.dockerignore" nextjs/.dockerignore
cp "$BENCH_FILES/nextjs.Dockerfile" nextjs/Dockerfile
cp "$BENCH_FILES/strapi.dockerignore" strapi/.dockerignore
cp "$BENCH_FILES/entrypoint.sh" strapi/entrypoint.sh
chmod +x strapi/entrypoint.sh
cp "$BENCH_FILES/strapi.Dockerfile" strapi/Dockerfile

(cd nextjs && docker build -q -t nourri-nextjs:1.0.0 .)
(cd strapi && docker build -q -t nourri-strapi:1.0.0 .)
