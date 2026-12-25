---
title: Relancer le registre avec l'authentification
points: 25
checks:
  - name: "Le registre est configuré en htpasswd"
    run: |-
      docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' registry
    expect:
      contains: "REGISTRY_AUTH=htpasswd"
  - name: "Sans identifiants, le registre répond 401"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://localhost:5000/v2/_catalog
    expect:
      equals: "401"
hints:
  - "Le volume registry_data garde les images : supprimer le conteneur registry ne les efface pas."
---

```bash
docker rm -f registry
docker run -d --name registry --restart unless-stopped -p 5000:5000 \
  -v registry_data:/var/lib/registry \
  -v ~/registry/auth:/auth:ro \
  -e REGISTRY_AUTH=htpasswd \
  -e REGISTRY_AUTH_HTPASSWD_REALM="Nourri Registry" \
  -e REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd \
  registry:2
```

```bash
curl -i http://localhost:5000/v2/_catalog                            # 401 Unauthorized
curl -u nourri:'MotDePasse!2025' http://localhost:5000/v2/_catalog   # OK
docker push localhost:5000/nourri-nextjs:1.0.0                       # « no basic auth credentials »
```
