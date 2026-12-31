---
title: Garder et compresser
points: 40
checks:
  - name: "Les fichiers de /assets/ sont gardés 30 jours par le navigateur, immuables"
    run: |-
      curl -s -D - -o /dev/null http://127.0.0.1:8090/assets/memo.css | tr -d '\r' | grep -i '^cache-control:' | tr '\n' ' '
    expect:
      matches: 'max-age=2592000.*immutable|immutable.*max-age=2592000'
  - name: "La page d'accueil, elle, n'est pas gardée 30 jours"
    run: |-
      curl -s -D - -o /dev/null http://127.0.0.1:8090/ | tr -d '\r' | grep -ic 'max-age=2592000'
    expect:
      equals: "0"
  - name: "Le CSS est compressé quand le navigateur l'accepte (gzip)"
    run: |-
      curl -s -D - -o /dev/null -H 'Accept-Encoding: gzip' http://127.0.0.1:8090/assets/memo.css | tr -d '\r' | grep -i '^content-encoding:' | awk '{print $2}'
    expect:
      equals: "gzip"
  - name: "La compression divise vraiment la taille (moins d'un tiers)"
    run: |-
      a=$(curl -s http://127.0.0.1:8090/assets/memo.css | wc -c); b=$(curl -s -H 'Accept-Encoding: gzip' http://127.0.0.1:8090/assets/memo.css | wc -c); [ "$b" -lt $((a / 3)) ] && echo "compressé" || echo "$a octets, puis $b"
    expect:
      equals: "compressé"
  - name: "Le rechargement s'est fait sans redémarrer le conteneur"
    run: |-
      docker inspect -f '{{.RestartCount}}' "$(docker compose ps -q proxy)"
    expect:
      equals: "0"
hints:
  - "expires 30d; écrit Cache-Control: max-age=2592000 ; add_header Cache-Control \"public, immutable\" ajoute un second en-tête."
  - "gzip_types doit citer text/css."
---

Complète `nginx/memo.conf` :

- les fichiers de `/assets/` gardés **30 jours** par le navigateur, marqués `immutable` ;
- la compression `gzip` pour le CSS, le JavaScript, le JSON et le SVG.

Puis teste et **recharge** (sans redémarrer) :

```bash
cd ~/memo-nginx
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
curl -sI http://127.0.0.1:8090/assets/memo.css | grep -i cache-control
curl -s -H 'Accept-Encoding: gzip' http://127.0.0.1:8090/assets/memo.css | wc -c
curl -s http://127.0.0.1:8090/assets/memo.css | wc -c
```
