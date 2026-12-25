#!/usr/bin/env bash
# Chapitre 29 : configuration de Traefik en bind mounts, Strapi derrière Traefik
source "$(dirname "$0")/lib.sh"

mkdir -p traefik/dynamic traefik/certs scripts
cp "$BENCH_FILES/traefik.yml" traefik/traefik.yml
cp "$BENCH_FILES/tls.yml" traefik/dynamic/tls.yml
cp "$BENCH_FILES/gen-certs.sh" scripts/gen-certs.sh
chmod +x scripts/gen-certs.sh
./scripts/gen-certs.sh >/dev/null 2>&1

# Machine jetable : si un service occupe déjà 80, 443 ou 8080, on le montre puis on libère le port
for port in 80 443 8080; do
  if sudo ss -ltnpH "sport = :$port" | grep -q .; then
    echo "port $port occupé : $(sudo ss -ltnpH "sport = :$port")" >&2
    sudo fuser -k "$port/tcp" || true
    sleep 1
  fi
done
docker run -d --name traefik --network nourri_web \
  -p 80:80 -p 443:443 -p 8080:8080 \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v "$(pwd)/traefik/traefik.yml:/etc/traefik/traefik.yml:ro" \
  -v "$(pwd)/traefik/dynamic:/etc/traefik/dynamic:ro" \
  -v "$(pwd)/traefik/certs:/etc/traefik/certs:ro" \
  traefik:v3.8 >/dev/null

docker rm -f strapi >/dev/null
docker run -d --name strapi --network nourri_internal "${STRAPI_ENV[@]}" \
  -e PUBLIC_URL=https://strapi.nourri.localhost \
  -v strapi_uploads:/opt/app/public/uploads \
  -l traefik.enable=true \
  -l 'traefik.http.routers.strapi.rule=Host(`strapi.nourri.localhost`)' \
  -l traefik.http.routers.strapi.entrypoints=websecure \
  -l traefik.http.routers.strapi.tls=true \
  -l traefik.http.services.strapi.loadbalancer.server.port=1337 \
  nourri-strapi:1.0.0 >/dev/null
docker network connect nourri_web strapi
wait_strapi
wait_url --resolve strapi.nourri.localhost:443:127.0.0.1 https://strapi.nourri.localhost/api/recettes
