---
title: Décrire les 4 services
points: 25
checks:
  - name: "Le fichier est valide et déclare les 4 services"
    run: |-
      docker compose config --services | sort | paste -sd' '
    expect:
      exit_code: 0
      equals: "nextjs postgres strapi traefik"
  - name: "Le réseau interne est vraiment interne"
    run: |-
      docker compose config --format json | python3 -c "import json,sys; print(json.load(sys.stdin)['networks']['internal'].get('internal'))"
    expect:
      equals: "True"
hints:
  - "Les fichiers de Traefik du chapitre 29 (traefik/traefik.yml, traefik/dynamic/tls.yml, traefik/certs/) doivent être dans ~/nourri."
  - "Plus de certificat ? ./scripts/gen-certs.sh"
---

Remplace `~/nourri/docker-compose.yml` par la stack complète. Les valeurs sont **en dur** pour l'instant : on ajoutera les healthchecks au chapitre 34 et le fichier `.env` au chapitre 35.

```yaml
name: nourri

services:
  traefik:
    image: traefik:v3.8
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
      - "8080:8080"       # tableau de bord (formation)
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - ./traefik/traefik.yml:/etc/traefik/traefik.yml:ro    # bind mounts (chapitre 29)
      - ./traefik/dynamic:/etc/traefik/dynamic:ro
      - ./traefik/certs:/etc/traefik/certs:ro
    networks:
      - web

  postgres:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_DB: nourri
      POSTGRES_USER: nourri
      POSTGRES_PASSWORD: nourri
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - internal
    deploy:
      resources:
        limits:
          memory: 512M      # cgroups (chapitre 08)

  strapi:
    build:
      context: ./strapi
    image: nourri-strapi:1.0.0
    restart: unless-stopped
    depends_on:
      - postgres
    environment:
      DATABASE_HOST: postgres
      DATABASE_PASSWORD: nourri
      PUBLIC_URL: https://strapi.nourri.localhost
      APP_KEYS: a,b,c,d
      API_TOKEN_SALT: s
      ADMIN_JWT_SECRET: s
      TRANSFER_TOKEN_SALT: s
      JWT_SECRET: s
      ENCRYPTION_KEY: s
    volumes:
      - strapi_uploads:/opt/app/public/uploads
    networks:
      - web
      - internal
    labels:
      - traefik.enable=true
      - traefik.http.routers.strapi.rule=Host(`strapi.nourri.localhost`)
      - traefik.http.routers.strapi.entrypoints=websecure
      - traefik.http.routers.strapi.tls=true
      - traefik.http.services.strapi.loadbalancer.server.port=1337

  nextjs:
    build:
      context: ./nextjs
      args:
        NEXT_PUBLIC_SITE_URL: https://nourri.localhost
    image: nourri-nextjs:1.0.0
    restart: unless-stopped
    depends_on:
      - strapi
    environment:
      STRAPI_URL: http://strapi:1337
    networks:
      - web
      - internal
    deploy:
      resources:
        limits:
          cpus: "1.0"
    labels:
      - traefik.enable=true
      - traefik.http.routers.nextjs.rule=Host(`nourri.localhost`)
      - traefik.http.routers.nextjs.entrypoints=websecure
      - traefik.http.routers.nextjs.tls=true
      - traefik.http.services.nextjs.loadbalancer.server.port=3000

networks:
  web:
    name: nourri_web
  internal:
    name: nourri_internal
    internal: true

volumes:
  postgres_data:
  strapi_uploads:
```

```bash
cd ~/nourri
ls traefik/certs                      # nourri.crt et nourri.key
docker compose config -q && echo "YAML OK"
```
