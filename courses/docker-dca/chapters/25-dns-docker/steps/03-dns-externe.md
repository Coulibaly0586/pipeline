---
title: Résoudre des noms externes et choisir son DNS
points: 20
checks:
  - name: "Depuis strapi, un nom externe se résout (via nourri_web)"
    run: |-
      docker exec strapi nslookup smtp.gmail.com
    expect:
      exit_code: 0
  - name: "--dns remplace le serveur DNS d'un conteneur"
    run: |-
      docker run --rm --dns 9.9.9.9 alpine:3.22 cat /etc/resolv.conf
    expect:
      contains: "nameserver 9.9.9.9"
hints:
  - "Strapi résout les noms externes parce qu'il est aussi sur nourri_web : sur nourri_internal seul, il ne sortirait pas."
---

```bash
docker exec strapi nslookup smtp.gmail.com      # 127.0.0.11, puis le DNS de l'hôte
cat /etc/resolv.conf                            # le DNS de l'hôte

# Niveau conteneur (sur le bridge par défaut)
docker run --rm --dns 9.9.9.9 alpine:3.22 cat /etc/resolv.conf    # nameserver 9.9.9.9
```

Pour le niveau global, ajoute `"dns": ["1.1.1.1", "8.8.8.8"]` à ton `daemon.json`, redémarre Docker, puis :

```bash
docker run --rm alpine:3.22 cat /etc/resolv.conf
```

> Sur un réseau créé par l'utilisateur, `/etc/resolv.conf` affiche toujours `127.0.0.11` : c'est le résolveur embarqué qui transmet ensuite au DNS choisi.
