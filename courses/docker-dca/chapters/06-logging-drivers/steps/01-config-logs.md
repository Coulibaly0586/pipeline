---
title: Vérifier la configuration de logs d'un conteneur
points: 30
checks:
  - name: "pg-logs utilise le driver json-file"
    run: |-
      docker inspect pg-logs --format '{{.HostConfig.LogConfig.Type}}'
    expect:
      equals: "json-file"
  - name: "pg-logs hérite de la rotation max-size=10m du daemon"
    run: |-
      docker inspect pg-logs --format '{{index .HostConfig.LogConfig.Config "max-size"}}'
    expect:
      equals: "10m"
hints:
  - "La rotation vient de daemon.json (chapitre 04). Si max-size est vide, le conteneur a été créé avant la modification : supprime-le et recrée-le."
---

Tu as configuré `json-file` avec `max-size 10m` et `max-file 3` au chapitre 04. Vérifions qu'un nouveau conteneur en hérite :

```bash
docker run -d --name pg-logs -e POSTGRES_PASSWORD=test postgres:16-alpine
docker inspect pg-logs --format '{{.HostConfig.LogConfig}}'
#   {json-file map[max-file:3 max-size:10m]}
```

Et le fichier brut, au format JSON :

```bash
sudo cat "$(docker inspect pg-logs --format '{{.LogPath}}')" | head -2
```
