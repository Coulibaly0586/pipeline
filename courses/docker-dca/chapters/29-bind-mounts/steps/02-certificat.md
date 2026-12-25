---
title: Générer le certificat de Nourri
points: 10
checks:
  - name: "Le certificat couvre nourri.localhost et tous ses sous-domaines"
    run: |-
      openssl x509 -in traefik/certs/nourri.crt -noout -ext subjectAltName
    expect:
      contains: "*.nourri.localhost"
hints:
  - "Le joker *.nourri.localhost couvre strapi.nourri.localhost, mais pas nourri.localhost lui-même : d'où les deux entrées."
---

Crée `~/nourri/scripts/gen-certs.sh` :

```sh
#!/bin/sh
# Génère un certificat auto-signé pour *.nourri.localhost (Traefik)
set -e
DIR="$(cd "$(dirname "$0")/.." && pwd)/traefik/certs"
mkdir -p "$DIR"
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout "$DIR/nourri.key" -out "$DIR/nourri.crt" \
  -subj "/CN=nourri.localhost" \
  -addext "subjectAltName=DNS:nourri.localhost,DNS:*.nourri.localhost"
echo "Certificat créé dans $DIR"
```

```bash
chmod +x ~/nourri/scripts/gen-certs.sh && ~/nourri/scripts/gen-certs.sh
```
