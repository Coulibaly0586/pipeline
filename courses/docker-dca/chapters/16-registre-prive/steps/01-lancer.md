---
title: Lancer le registre
points: 25
checks:
  - name: "Le conteneur registry tourne"
    run: |-
      docker inspect -f '{{.State.Running}}' registry
    expect:
      equals: "true"
  - name: "Ses données sont dans le volume registry_data"
    run: |-
      docker inspect -f '{{range .Mounts}}{{.Name}} {{end}}' registry
    expect:
      contains: "registry_data"
  - name: "L'API V2 répond sur le port 5000"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://localhost:5000/v2/
    expect:
      matches: "^(200|401)$"
hints:
  - "La réponse 401 est acceptée : elle apparaîtra quand tu activeras l'authentification au chapitre 17."
---

```bash
docker run -d --name registry --restart unless-stopped \
  -p 5000:5000 -v registry_data:/var/lib/registry registry:2

docker logs registry
curl http://localhost:5000/v2/              # {} : l'API V2 répond
curl http://localhost:5000/v2/_catalog      # {"repositories":[]}
```

Note le `--restart unless-stopped` (chapitre 03) et le volume nommé : si le conteneur est supprimé, les images stockées restent.
