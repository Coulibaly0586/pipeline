---
title: Écrire la configuration de Traefik sur l'hôte
points: 15
checks:
  - name: "traefik.yml et dynamic/tls.yml existent"
    run: |-
      test -f traefik/traefik.yml && test -f traefik/dynamic/tls.yml
  - name: "Seuls les conteneurs marqués traefik.enable=true sont exposés"
    run: |-
      grep -Eq 'exposedByDefault:[[:space:]]*false' traefik/traefik.yml
hints:
  - "Sans exposedByDefault: false, Traefik publierait TOUS les conteneurs, y compris PostgreSQL."
---

```bash
mkdir -p ~/nourri/traefik/dynamic ~/nourri/traefik/certs
```

`~/nourri/traefik/traefik.yml` (configuration **statique**) :

```yaml
api:
  dashboard: true
  insecure: true          # tableau de bord sur :8080 (formation uniquement !)

entryPoints:
  web:
    address: ":80"
    http:
      redirections:
        entryPoint:
          to: websecure
          scheme: https
  websecure:
    address: ":443"

providers:
  docker:
    endpoint: "unix:///var/run/docker.sock"
    exposedByDefault: false   # seuls les conteneurs avec traefik.enable=true
    network: nourri_web
  file:
    directory: /etc/traefik/dynamic
    watch: true

log:
  level: INFO
accessLog: {}
```

`~/nourri/traefik/dynamic/tls.yml` (configuration **dynamique**, rechargée à chaud) :

```yaml
tls:
  stores:
    default:
      defaultCertificate:
        certFile: /etc/traefik/certs/nourri.crt
        keyFile: /etc/traefik/certs/nourri.key
```
