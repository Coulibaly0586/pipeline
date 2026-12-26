---
title: L'image
points: 35
checks:
  - name: "L'image registry.nourri.local:5000/memo:1.0.0 existe"
    run: |-
      docker image inspect registry.nourri.local:5000/memo:1.0.0 --format '{{.Os}}'
    expect:
      equals: "linux"
  - name: "Elle ne tourne pas en root"
    run: |-
      u=$(docker image inspect registry.nourri.local:5000/memo:1.0.0 --format '{{.Config.User}}'); if [ -n "$u" ] && [ "$u" != root ] && [ "${u%%:*}" != 0 ]; then echo "non root"; else echo "root (USER='$u')"; fi
    expect:
      equals: "non root"
  - name: "Elle déclare un healthcheck"
    run: |-
      docker image inspect registry.nourri.local:5000/memo:1.0.0 --format '{{if .Config.Healthcheck}}oui{{else}}non{{end}}'
    expect:
      equals: "oui"
  - name: "Elle pèse moins de 250 Mo"
    run: |-
      docker image inspect registry.nourri.local:5000/memo:1.0.0 --format '{{.Size}}'
    expect:
      lt: 250000000
  - name: "Le dossier memo/ a un .dockerignore"
    run: |-
      test -s memo/.dockerignore && echo présent
    expect:
      equals: "présent"
hints:
  - "Une image de base python:3.12-slim pèse environ 130 Mo ; python:3.12 en pèse plus de 1 Go."
  - "USER avec un utilisateur créé dans l'image (useradd) ; le dossier des données doit lui appartenir."
  - "Pas de curl dans l'image slim : le healthcheck peut appeler python3 -c \"import urllib.request; …\"."
---

**Ce qui est attendu**, dans `~/nourri/memo/` :

- un `Dockerfile` qui construit l'image `registry.nourri.local:5000/memo:1.0.0` ;
- un processus qui tourne avec un **utilisateur non root** ;
- un **healthcheck** qui interroge `/sante` ;
- une image de **moins de 250 Mo** ;
- un `.dockerignore` (ni `data/`, ni fichiers inutiles dans le contexte de build).
