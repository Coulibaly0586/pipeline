---
title: Les compteurs, en interne seulement
points: 40
checks:
  - name: "stub_status répond depuis le conteneur"
    run: |-
      docker compose exec -T proxy wget -qO- http://127.0.0.1/nginx_status | head -n 1
    expect:
      matches: '^Active connections: [0-9]+'
  - name: "Depuis l'extérieur, il est refusé (403)"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/nginx_status
    expect:
      equals: "403"
  - name: "Le compteur de requêtes avance"
    run: |-
      a=$(docker compose exec -T proxy wget -qO- http://127.0.0.1/nginx_status | sed -n 3p | awk '{print $3}'); for i in 1 2 3 4 5; do curl -s -o /dev/null http://127.0.0.1:8090/; done; b=$(docker compose exec -T proxy wget -qO- http://127.0.0.1/nginx_status | sed -n 3p | awk '{print $3}'); [ "$b" -gt "$a" ] && echo "avance"
    expect:
      equals: "avance"
hints:
  - "Depuis ta machine, la requête arrive par le réseau Docker, pas depuis 127.0.0.1 du conteneur : elle est refusée, c'est voulu."
---

Expose les compteurs de nginx sur `/nginx_status`, **seulement** depuis le conteneur lui-même :

```bash
cd ~/memo-nginx
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
docker compose exec proxy wget -qO- http://127.0.0.1/nginx_status
curl -s -o /dev/null -w "depuis l'extérieur : %{http_code}\n" http://127.0.0.1:8090/nginx_status
```
