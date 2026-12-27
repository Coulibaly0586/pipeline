---
title: Une machine dans les deux réseaux
points: 40
checks:
  - name: "Le proxy a une adresse dans chaque réseau : 10.10.1.10 et 10.10.2.2"
    run: |-
      docker compose exec -T proxy ip -4 -o addr | awk '$2 != "lo" {print $4}' | sort | tr '\n' ' '
    expect:
      equals: "10.10.1.10/24 10.10.2.2/24 "
  - name: "Depuis le proxy, Mémo répond"
    run: |-
      docker compose exec -T proxy wget -qO- http://10.10.2.10:8080/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Depuis outils, le port 80 du proxy est ouvert"
    run: |-
      docker compose exec -T outils nc -z -w 3 10.10.1.10 80 && echo "ouvert"
    expect:
      equals: "ouvert"
  - name: "adresses.txt donne le réseau et le nombre d'adresses d'un /28"
    run: |-
      grep -ciE "10\.10\.1\.16/28.*14|14.*10\.10\.1\.16/28" adresses.txt
    expect:
      gt: 0
hints:
  - "Dans l'image nginx:alpine, ip et wget viennent de busybox : pas de curl."
  - "Un /28 laisse 4 bits pour les machines : 16 adresses, moins le réseau et la diffusion."
---

Le proxy (nginx), relié aux **deux** réseaux. Ajoute-le à `compose.yaml`, avant `networks:` :

```yaml
  proxy:
    image: nginx:1.29-alpine
    networks:
      front:
        ipv4_address: 10.10.1.10
      back:
        ipv4_address: 10.10.2.2
    depends_on: [memo]
    restart: unless-stopped
```

```bash
docker compose up -d
docker compose exec proxy ip -4 addr               # eth0 et eth1 : une adresse par réseau
docker compose exec proxy ip route                 # deux réseaux directement reliés
docker compose exec proxy wget -qO- http://10.10.2.10:8080/sante
docker compose exec outils nc -zv -w 3 10.10.1.10 80
```

Le proxy joint Mémo, et `outils` joint le proxy : il ne reste qu'à lui apprendre à faire suivre les requêtes (chapitre 4).

Un peu de calcul pour finir. Un collègue propose de réserver `10.10.1.16/28` aux futures machines de supervision. Dans `adresses.txt`, note ce réseau et le nombre de machines qu'il peut contenir, par exemple :

```text
10.10.1.16/28 : de 10.10.1.17 à 10.10.1.30, soit 14 machines (réseau 10.10.1.16, diffusion 10.10.1.31)
```

> 💡 Pour vérifier un calcul : `docker compose exec outils ipcalc 10.10.1.16/28`.
