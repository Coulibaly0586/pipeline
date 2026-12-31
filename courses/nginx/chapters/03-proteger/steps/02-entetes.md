---
title: Les en-têtes de sécurité, partout
points: 40
checks:
  - name: "La page d'accueil a les trois en-têtes de sécurité"
    run: |-
      curl -s -D - -o /dev/null http://127.0.0.1:8090/ | tr -d '\r' | grep -ciE '^(x-content-type-options: nosniff|x-frame-options: deny|referrer-policy: )'
    expect:
      equals: "3"
  - name: "Les fichiers de /assets/ les ont aussi (le piège de l'héritage est évité)"
    run: |-
      curl -s -D - -o /dev/null http://127.0.0.1:8090/assets/memo.css | tr -d '\r' | grep -ciE '^(x-content-type-options: nosniff|x-frame-options: deny|referrer-policy: )'
    expect:
      equals: "3"
  - name: "L'API aussi"
    run: |-
      curl -s -D - -o /dev/null http://127.0.0.1:8090/api/sante | tr -d '\r' | grep -ciE '^(x-content-type-options: nosniff|x-frame-options: deny|referrer-policy: )'
    expect:
      equals: "3"
  - name: "L'en-tête Server ne donne plus la version"
    run: |-
      curl -s -D - -o /dev/null http://127.0.0.1:8090/ | tr -d '\r' | grep -i '^server:'
    expect:
      equals: "Server: nginx"
hints:
  - "Monte nginx/securite.inc dans le conteneur, à côté de memo.conf (dans /etc/nginx/conf.d/), et inclus-le dans chaque location."
  - "Attention : /etc/nginx/conf.d/*.conf est chargé automatiquement ; un fichier .inc ne l'est pas, c'est voulu."
---

Ajoute les en-têtes de sécurité de la théorie à **toutes** les réponses (pages, fichiers de `/assets/`, API), avec un fichier inclus, et masque la version de nginx :

```yaml
# compose.yaml, service proxy : le fichier inclus
    volumes:
      - ./nginx/memo.conf:/etc/nginx/conf.d/default.conf:ro
      - ./nginx/securite.inc:/etc/nginx/conf.d/securite.inc:ro
      - ./site:/usr/share/nginx/html:ro
```

```bash
cd ~/memo-nginx
docker compose up -d
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
curl -sI http://127.0.0.1:8090/assets/memo.css
```

Fais l'expérience du piège : mets les `add_header` dans le bloc `server` seulement, recharge, et regarde les en-têtes de `/assets/memo.css`.
