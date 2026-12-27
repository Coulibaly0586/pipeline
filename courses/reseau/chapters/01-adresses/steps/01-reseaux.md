---
title: Deux réseaux isolés
points: 40
checks:
  - name: "outils a l'adresse 10.10.1.20/24 sur le réseau front"
    run: |-
      docker compose exec -T outils ip -4 -o addr show eth0 | awk '{print $4}'
    expect:
      equals: "10.10.1.20/24"
  - name: "Mémo a l'adresse 10.10.2.10 sur le réseau back"
    run: |-
      docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' "$(docker compose ps -q memo)"
    expect:
      contains: "10.10.2.10"
  - name: "outils ne peut pas joindre Mémo : aucun réseau en commun"
    run: |-
      docker compose exec -T outils curl -s -m 3 http://10.10.2.10:8080/sante || echo "injoignable"
    expect:
      contains: "injoignable"
  - name: "routes.txt garde la table de routage d'outils"
    run: |-
      grep -c "10.10.1.0/24 dev eth0" routes.txt
    expect:
      gt: 0
hints:
  - "docker compose exec outils ip route : la table de routage vue depuis le conteneur."
  - "Si Compose refuse les sous-réseaux, un autre réseau Docker de ta machine utilise peut-être déjà 10.10.x.x : docker network ls."
---

Récupère Mémo (la même application que dans le cours Observabilité) :

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
mkdir -p ~/memo-reseau && cp -r /tmp/pipeline/projets/obs-memo ~/memo-reseau/app && rm -rf /tmp/pipeline
cd ~/memo-reseau
```

Le fichier `compose.yaml` : deux réseaux aux adresses choisies, Mémo dans `back`, le poste `outils` dans `front`.

```yaml
services:
  memo:
    build: ./app
    networks:
      back:
        ipv4_address: 10.10.2.10
    restart: unless-stopped

  outils:
    image: nicolaka/netshoot:v0.17
    command: ["sleep", "infinity"]
    networks:
      front:
        ipv4_address: 10.10.1.20
    restart: unless-stopped

networks:
  front:
    ipam:
      config:
        - subnet: 10.10.1.0/24
  back:
    ipam:
      config:
        - subnet: 10.10.2.0/24
```

```bash
docker compose up -d --build
docker compose exec outils ip -4 addr show eth0
docker compose exec outils ip route | tee routes.txt
docker compose exec outils curl -m 3 http://10.10.2.10:8080/sante      # timeout : pas de chemin
```

Lis `routes.txt` : le réseau `10.10.1.0/24` est joint directement ; tout le reste part vers la passerelle `10.10.1.1` (l'hôte Docker), qui n'a aucune raison de faire suivre vers un autre réseau isolé.
