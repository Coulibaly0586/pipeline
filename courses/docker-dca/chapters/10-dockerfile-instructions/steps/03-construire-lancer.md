---
title: Construire l'image et lancer le conteneur
points: 25
checks:
  - name: "L'image nourri-nextjs:naive existe"
    run: |-
      docker image inspect nourri-nextjs:naive
  - name: "Le conteneur « nextjs-naive » est démarré"
    run: |-
      docker inspect -f '{{.State.Running}}' nextjs-naive
    expect:
      equals: "true"
  - name: "Le site répond sur http://localhost:3000"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://localhost:3000
    expect:
      equals: "200"
hints:
  - "`-f Dockerfile.naive` indique le fichier, le `.` final est le contexte."
  - "`-p 3000:3000` = port de l'hôte : port du conteneur. Sans lui, `EXPOSE` seul ne suffit pas."
---

```bash
cd ~/nourri/nextjs
docker build -f Dockerfile.naive -t nourri-nextjs:naive .
docker run -d --name nextjs-naive -p 3000:3000 nourri-nextjs:naive
docker logs nextjs-naive            # attends la ligne "Ready"
curl -s http://localhost:3000 | grep -o "Strapi injoignable"
```

Pour ouvrir le site depuis ton navigateur, il te faut l'adresse de la VM. La commande dépend de ton installation :

```bash tab="VM Linux"
hostname -I          # la 1re adresse affichée est celle de la VM
```

```bash tab="Multipass"
multipass list       # colonne IPv4 de ta VM
```

```bash tab="WSL 2"
# Rien à chercher : WSL 2 redirige localhost vers Windows.
# Ouvre directement http://localhost:3000
```

Ouvre `http://IP_VM:3000` : la page s'affiche avec le bandeau « Strapi injoignable ». C'est **normal**, Strapi n'existe pas encore.

> Garde le conteneur démarré jusqu'à la validation de l'étape.
