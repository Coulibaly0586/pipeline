---
title: Limiter le débit, et la taille
points: 40
checks:
  - name: "Une rafale de 40 lectures de /api/notes : des refus 429"
    run: |-
      n=0; for i in $(seq 40); do c=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/api/notes); [ "$c" = 429 ] && n=$((n + 1)); done; sleep 3; [ "$n" -gt 0 ] && echo "limité" || echo "aucun refus"
    expect:
      equals: "limité"
  - name: "La même rafale sur /api/sante : aucun refus (les sondes ne sont jamais limitées)"
    run: |-
      n=0; for i in $(seq 40); do c=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/api/sante); [ "$c" = 200 ] || n=$((n + 1)); done; echo "$n refus"
    expect:
      equals: "0 refus"
  - name: "Une note de 2 Ko est refusée par nginx (413)"
    run: |-
      corps=$(python3 -c "print('{\"texte\": \"' + 'x' * 2000 + '\"}')"); curl -s -o /dev/null -w '%{http_code}' -X POST -d "$corps" http://127.0.0.1:8090/api/notes
    expect:
      equals: "413"
  - name: "Une note normale passe toujours"
    run: |-
      sleep 3; curl -s -o /dev/null -w '%{http_code}' -X POST -d '{"texte": "petite note"}' http://127.0.0.1:8090/api/notes
    expect:
      equals: "201"
hints:
  - "limit_req_zone se déclare au niveau http (dans memo.conf, hors du bloc server) ; limit_req, dans la location."
  - "Une location à part pour les notes : location = /api/notes { … }, avec son propre proxy_pass (rewrite ou URI complète)."
  - "client_max_body_size 1k; dans la location des notes."
---

Protège l'adresse des notes, `/api/notes`, sans toucher à `/api/sante` :

- **5 requêtes par seconde** par client, une rafale de **10** tolérée, au-delà un **429** ;
- une requête de plus de **1 Ko** refusée (**413**).

```bash
cd ~/memo-nginx
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
for i in $(seq 30); do curl -s -o /dev/null -w '%{http_code} ' http://127.0.0.1:8090/api/notes; done; echo
```
