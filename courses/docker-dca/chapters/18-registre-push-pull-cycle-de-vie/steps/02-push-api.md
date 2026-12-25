---
title: Pousser les deux images et explorer l'API V2
points: 25
checks:
  - name: "Le dépôt nourri-strapi est dans le registre"
    run: |-
      docker exec registry ls /var/lib/registry/docker/registry/v2/repositories
    expect:
      contains: "nourri-strapi"
  - name: "L'API V2 liste le tag 1.0.0 de nourri-strapi"
    run: |-
      CRED=$(python3 -c "import json, os, base64; c = json.load(open(os.path.expanduser('~/.docker/config.json'))); print(base64.b64decode(c['auths']['localhost:5000']['auth']).decode())")
      curl -s -u "$CRED" http://localhost:5000/v2/nourri-strapi/tags/list
    expect:
      exit_code: 0
      contains: '"1.0.0"'
hints:
  - "Observe la sortie de docker push : « Layer already exists » apparaît pour les layers déjà présents."
---

```bash
docker tag nourri-strapi:1.0.0 localhost:5000/nourri-strapi:1.0.0
docker push localhost:5000/nourri-nextjs:1.0.0      # « Layer already exists » partout
docker push localhost:5000/nourri-strapi:1.0.0      # les layers de node:22-alpine sont-ils déjà là ?
```

Explore avec l'API V2 :

```bash
AUTH="-u nourri:MotDePasse!2025"
curl -s $AUTH http://localhost:5000/v2/_catalog
curl -s $AUTH http://localhost:5000/v2/nourri-strapi/tags/list
```

Puis un pull « depuis zéro » :

```bash
docker rmi localhost:5000/nourri-strapi:1.0.0
docker pull localhost:5000/nourri-strapi:1.0.0
docker images --digests | grep nourri
```
