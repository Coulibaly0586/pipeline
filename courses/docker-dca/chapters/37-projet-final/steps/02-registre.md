---
title: Le registre
points: 20
checks:
  - name: "Le registre privé connaît memo:1.0.0"
    run: |-
      CRED=$(python3 -c "import json, os, base64; c = json.load(open(os.path.expanduser('~/.docker/config.json'))); print(base64.b64decode(c['auths']['registry.nourri.local:5000']['auth']).decode())"); curl -s -u "$CRED" --cacert ~/registry/certs/ca.crt https://registry.nourri.local:5000/v2/memo/tags/list
    expect:
      contains: '"1.0.0"'
  - name: "L'image du registre est bien celle construite ici (même digest)"
    run: |-
      docker image inspect registry.nourri.local:5000/memo:1.0.0 --format '{{range .RepoDigests}}{{.}} {{end}}'
    expect:
      contains: "registry.nourri.local:5000/memo@sha256:"
hints:
  - "Le registre et la connexion (docker login) sont ceux des chapitres 16 à 21."
  - "RepoDigests n'est rempli qu'après un push (ou un pull) depuis le registre."
---

**Ce qui est attendu :**

- l'image `memo:1.0.0` **publiée** dans le registre privé `registry.nourri.local:5000`, avec son tag de version ;
- la stack de l'étape suivante tirera l'image **depuis ce registre**, comme le ferait un autre serveur.
