---
title: Autoriser la suppression dans le registre
points: 15
checks:
  - name: "La suppression est activée (REGISTRY_STORAGE_DELETE_ENABLED=true)"
    run: |-
      docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' registry
    expect:
      contains: "REGISTRY_STORAGE_DELETE_ENABLED=true"
  - name: "L'authentification est toujours active"
    run: |-
      docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' registry
    expect:
      contains: "REGISTRY_AUTH=htpasswd"
hints:
  - "On recrée le conteneur avec une variable de plus : garde bien toutes celles du chapitre 17."
---

```bash
docker rm -f registry
docker run -d --name registry --restart unless-stopped -p 5000:5000 \
  -v registry_data:/var/lib/registry -v ~/registry/auth:/auth:ro \
  -e REGISTRY_AUTH=htpasswd -e REGISTRY_AUTH_HTPASSWD_REALM="Nourri Registry" \
  -e REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd \
  -e REGISTRY_STORAGE_DELETE_ENABLED=true \
  registry:2
```
