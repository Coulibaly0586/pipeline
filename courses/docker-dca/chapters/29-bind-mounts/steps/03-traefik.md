---
title: Lancer Traefik avec ses bind mounts en lecture seule
points: 25
checks:
  - name: "Traefik tourne"
    run: |-
      docker inspect -f '{{.State.Running}}' traefik
    expect:
      equals: "true"
  - name: "traefik.yml est un bind mount en lecture seule"
    run: |-
      docker inspect -f '{{range .Mounts}}{{.Type}}:{{.Destination}}:{{.RW}} {{end}}' traefik
    expect:
      contains: "bind:/etc/traefik/traefik.yml:false"
  - name: "Le socket Docker est monté en lecture seule"
    run: |-
      docker inspect -f '{{range .Mounts}}{{.Type}}:{{.Destination}}:{{.RW}} {{end}}' traefik
    expect:
      contains: "bind:/var/run/docker.sock:false"
hints:
  - "RW=false correspond au :ro de la commande."
  - "Lance la commande depuis ~/nourri : $(pwd) doit pointer vers le dossier qui contient traefik/."
  - "« address already in use » sur 80 ou 443 : un autre serveur web tourne déjà (nginx du cours Linux ?). sudo ss -ltnp | grep -E ':(80|443) ' le montre ; sudo systemctl stop nginx le libère."
---

```bash
cd ~/nourri
docker run -d --name traefik --network nourri_web \
  -p 80:80 -p 443:443 -p 8080:8080 \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v $(pwd)/traefik/traefik.yml:/etc/traefik/traefik.yml:ro \
  -v $(pwd)/traefik/dynamic:/etc/traefik/dynamic:ro \
  -v $(pwd)/traefik/certs:/etc/traefik/certs:ro \
  traefik:v3.8
docker logs traefik
```

Compare les deux types de montage :

```bash
docker inspect traefik  --format '{{json .Mounts}}' | python3 -m json.tool   # "Type": "bind"
docker inspect postgres --format '{{json .Mounts}}' | python3 -m json.tool   # "Type": "volume"
docker exec traefik sh -c 'echo x >> /etc/traefik/traefik.yml'               # Read-only file system ✅
```
