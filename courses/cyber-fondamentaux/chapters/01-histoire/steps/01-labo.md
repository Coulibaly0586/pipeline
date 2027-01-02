---
title: Monter le labo
points: 30
checks:
  - name: "Le site de la clinique répond sur 127.0.0.1:8040"
    run: |-
      curl -s http://127.0.0.1:8040/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['etat'])"
    expect:
      equals: "ok"
  - name: "Il n'est joignable que depuis ta machine : le port n'est ouvert que sur 127.0.0.1"
    run: |-
      docker inspect akwaba --format '{{range $p, $c := .NetworkSettings.Ports}}{{range $c}}{{.HostIp}} {{end}}{{end}}' | xargs
    expect:
      equals: "127.0.0.1"
hints:
  - "« port is already allocated » : un autre programme utilise le port 8040. Arrête-le, ou cherche-le avec docker ps."
  - "Le site ne répond pas : docker logs akwaba dit pourquoi."
---

Il te faut un terminal Linux (ou WSL sous Windows) avec Docker, Git et Python 3. Aucune connaissance en sécurité n'est supposée ; si les commandes `cd`, `grep` ou `nano` sont nouvelles pour toi, commence par le cours **Linux**.

Récupère le labo dans `~/cyber-akwaba` :

```bash
mkdir -p ~/cyber-akwaba && cd ~/cyber-akwaba
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/cyber-akwaba
cp -r /tmp/pipeline/projets/cyber-akwaba/. . && rm -rf /tmp/pipeline
cat README.md
```

Démarre le site, et vérifie **d'où** il est joignable :

```bash
cd ~/cyber-akwaba
docker compose up -d
curl --retry 10 --retry-delay 1 --retry-all-errors http://127.0.0.1:8040/sante
docker port akwaba
```

`127.0.0.1:8040`, et pas `0.0.0.0:8040` : le site est vulnérable, personne d'autre que toi ne doit pouvoir l'atteindre, même sur ton Wi-Fi. C'est la première règle d'un labo, et elle tient en une ligne de `compose.yaml`.
