---
title: Servir le registre en HTTPS
points: 20
checks:
  - name: "Le registre répond en HTTPS avec un certificat de confiance (401 = authentification exigée)"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' --cacert ~/registry/certs/ca.crt https://registry.nourri.local:5000/v2/
    expect:
      equals: "401"
  - name: "Le registre ne répond plus en HTTP"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://registry.nourri.local:5000/v2/
    expect:
      equals: "400"
hints:
  - "curl renvoie 000 si le certificat est refusé : vérifie l'option --cacert et le nom utilisé (pas localhost)."
  - "Un registre en HTTPS répond « 400 Bad Request » à une requête HTTP."
---

```bash
docker rm -f registry
docker run -d --name registry --restart unless-stopped -p 5000:5000 \
  -v registry_data:/var/lib/registry \
  -v ~/registry/auth:/auth:ro \
  -v ~/registry/certs:/certs:ro \
  -e REGISTRY_AUTH=htpasswd -e REGISTRY_AUTH_HTPASSWD_REALM="Nourri Registry" \
  -e REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd \
  -e REGISTRY_STORAGE_DELETE_ENABLED=true \
  -e REGISTRY_HTTP_TLS_CERTIFICATE=/certs/domain.crt \
  -e REGISTRY_HTTP_TLS_KEY=/certs/domain.key \
  registry:2
```

Sans la CA, le client refuse :

```bash
docker login registry.nourri.local:5000
#   x509: certificate signed by unknown authority
```

> Les vérifications des chapitres 16 à 20 interrogeaient `http://localhost:5000` : elles ne passeront plus maintenant que le registre est en HTTPS. C'est normal, et c'est même le but.
