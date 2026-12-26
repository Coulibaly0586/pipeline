---
title: La stack
points: 45
checks:
  - name: "La stack Compose memo a un conteneur en bonne santé (healthy)"
    run: |-
      docker ps --filter label=com.docker.compose.project=memo --filter health=healthy --format '{{.Image}}'
    expect:
      equals: "registry.nourri.local:5000/memo:1.0.0"
  - name: "Mémo répond en HTTPS sur https://memo.nourri.localhost, par le Traefik de Nourri"
    run: |-
      curl -sk --resolve memo.nourri.localhost:443:127.0.0.1 https://memo.nourri.localhost/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Il est branché sur le réseau de Traefik (nourri_web)"
    run: |-
      docker inspect $(docker ps -q --filter label=com.docker.compose.project=memo) --format '{{range $n, $_ := .NetworkSettings.Networks}}{{$n}} {{end}}'
    expect:
      contains: "nourri_web"
  - name: "Ses notes sont dans un volume nommé, monté sur MEMO_DATA_DIR"
    run: |-
      docker inspect $(docker ps -q --filter label=com.docker.compose.project=memo) | python3 -c "import json,sys; c=json.load(sys.stdin)[0]; env=dict(e.split('=',1) for e in c['Config']['Env']); d=env.get('MEMO_DATA_DIR','data'); d=d if d.startswith('/') else c['Config']['WorkingDir'].rstrip('/')+'/'+d; print(any(m['Type']=='volume' and m['Destination'].rstrip('/')==d.rstrip('/') for m in c['Mounts']))"
    expect:
      equals: "True"
  - name: "Limite de mémoire et politique de redémarrage"
    run: |-
      docker inspect $(docker ps -q --filter label=com.docker.compose.project=memo) --format '{{gt .HostConfig.Memory 0}} {{.HostConfig.RestartPolicy.Name}}'
    expect:
      matches: "^true (unless-stopped|always)$"
hints:
  - "Le réseau de Traefik existe déjà : déclare-le external: true, sous son nom nourri_web."
  - "Les labels de Traefik sont ceux de nextjs et strapi au chapitre 33 (entrypoint websecure, tls=true, port du service)."
  - "Le nom de la stack se fixe avec name: memo en tête du compose.yaml."
  - "healthy suppose que le healthcheck réussit : vérifie-le avec docker inspect --format '{{json .State.Health}}'."
---

**Ce qui est attendu**, avec `~/nourri/memo/compose.yaml` :

- une stack Compose nommée **`memo`**, distincte de `nourri`, qui utilise l'image **du registre** ;
- un conteneur **healthy** ;
- Mémo publié par le **Traefik de Nourri** sur `https://memo.nourri.localhost` (réseau `nourri_web`, labels) ;
- les notes dans un **volume nommé**, monté sur le dossier `MEMO_DATA_DIR` ;
- une **limite de mémoire** et un redémarrage automatique (`unless-stopped` ou `always`).

✔️ **Projet terminé.** Tu as pris une application inconnue et tu l'as livrée sur une vraie plateforme : image propre, versionnée et publiée, déployée à côté des autres services sans rien casser. C'est le cœur du métier, et la matière de la certification DCA.
