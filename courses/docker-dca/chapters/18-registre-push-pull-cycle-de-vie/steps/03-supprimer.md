---
title: Supprimer une version du registre (manifest, puis garbage collect)
points: 25
checks:
  - name: "La version jetable a bien été créée en local"
    run: |-
      docker image inspect localhost:5000/nourri-nextjs:0.0.1-test
  - name: "Le registre ne liste plus 0.0.1-test"
    run: |-
      CRED=$(python3 -c "import json, os, base64; c = json.load(open(os.path.expanduser('~/.docker/config.json'))); print(base64.b64decode(c['auths']['localhost:5000']['auth']).decode())")
      curl -s -u "$CRED" http://localhost:5000/v2/nourri-nextjs/tags/list
    expect:
      exit_code: 0
      not_contains: "0.0.1-test"
hints:
  - "Le DELETE se fait par digest, jamais par tag : récupère-le dans l'en-tête Docker-Content-Digest."
  - "Les en-têtes Accept sont nécessaires pour obtenir le bon digest (format Docker ou OCI)."
---

Pousse une version « jetable » :

```bash
docker tag nourri-nextjs:naive localhost:5000/nourri-nextjs:0.0.1-test
docker push localhost:5000/nourri-nextjs:0.0.1-test
```

Récupère son **digest** dans l'en-tête `Docker-Content-Digest` :

```bash
AUTH="-u nourri:MotDePasse!2025"
DIGEST=$(curl -sI $AUTH \
  -H "Accept: application/vnd.docker.distribution.manifest.v2+json" \
  -H "Accept: application/vnd.oci.image.index.v1+json" \
  -H "Accept: application/vnd.oci.image.manifest.v1+json" \
  http://localhost:5000/v2/nourri-nextjs/manifests/0.0.1-test \
  | grep -i docker-content-digest | awk '{print $2}' | tr -d '\r')
echo $DIGEST
```

Supprime le manifest, puis libère réellement l'espace :

```bash
curl -s $AUTH -X DELETE http://localhost:5000/v2/nourri-nextjs/manifests/$DIGEST -w "%{http_code}\n"   # 202
curl -s $AUTH http://localhost:5000/v2/nourri-nextjs/tags/list     # 0.0.1-test a disparu
docker exec registry bin/registry garbage-collect --delete-untagged /etc/docker/registry/config.yml
```
