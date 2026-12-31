---
title: La liste des notes en cache
points: 40
checks:
  - name: "Deux lectures de suite : MISS (ou EXPIRED), puis HIT"
    run: |-
      sleep 6; a=$(curl -s -D - -o /dev/null http://127.0.0.1:8090/api/notes | tr -d '\r' | grep -i '^x-cache-status:' | awk '{print $2}'); b=$(curl -s -D - -o /dev/null http://127.0.0.1:8090/api/notes | tr -d '\r' | grep -i '^x-cache-status:' | awk '{print $2}'); echo "$a $b"
    expect:
      matches: '^(MISS|EXPIRED) HIT$'
  - name: "La réponse en cache reste fraîche 5 secondes"
    run: |-
      grep -cE 'proxy_cache_valid +200 +5s' nginx/memo.conf
    expect:
      equals: "1"
  - name: "Les écritures ne sont jamais en cache (un POST arrive toujours à Mémo)"
    run: |-
      sleep 3; curl -s -o /dev/null -w '%{http_code}' -X POST -d '{"texte": "jamais en cache"}' http://127.0.0.1:8090/api/notes
    expect:
      equals: "201"
hints:
  - "proxy_cache_path se déclare au niveau http, hors du bloc server."
  - "Le dossier /var/cache/nginx existe déjà dans l'image officielle."
---

Mets en cache la liste des notes (`GET /api/notes`) pendant **5 secondes**, avec l'en-tête `X-Cache-Status` pour voir le cache travailler.

```bash
cd ~/memo-nginx
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
for i in 1 2 3; do curl -sI http://127.0.0.1:8090/api/notes | grep -i x-cache; done
sleep 6; curl -sI http://127.0.0.1:8090/api/notes | grep -i x-cache
```
