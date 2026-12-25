---
title: Pousser toutes les versions
points: 25
checks:
  - name: "Le registre liste les tags 1.0 et latest de nourri-nextjs"
    run: |-
      CRED=$(python3 -c "import json, os, base64; c = json.load(open(os.path.expanduser('~/.docker/config.json'))); print(base64.b64decode(c['auths']['localhost:5000']['auth']).decode())")
      curl -s -u "$CRED" http://localhost:5000/v2/nourri-nextjs/tags/list | python3 -c "import json, sys; t = json.load(sys.stdin)['tags']; print('1.0' in t and 'latest' in t)"
    expect:
      equals: "True"
  - name: "Le dépôt nourri-postgres est dans le registre"
    run: |-
      docker exec registry ls /var/lib/registry/docker/registry/v2/repositories
    expect:
      contains: "nourri-postgres"
hints:
  - "Pousser 1.0 et latest est instantané : tous les layers sont déjà dans le registre."
---

```bash
REG=localhost:5000
for img in nourri-nextjs:1.0.0 nourri-nextjs:1.0 nourri-nextjs:latest \
           nourri-strapi:1.0.0-alpine nourri-postgres:16; do
  docker push $REG/$img
done

curl -s -u nourri:'MotDePasse!2025' http://$REG/v2/_catalog
curl -s -u nourri:'MotDePasse!2025' http://$REG/v2/nourri-nextjs/tags/list
```

Observe le push de `1.0` et `latest` : rien n'est renvoyé, seul le tag est ajouté.
