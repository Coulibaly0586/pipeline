---
title: Le site de Mémo
points: 40
checks:
  - name: "nginx 1.30 sert la page d'accueil"
    run: |-
      echo "$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/) $(docker compose exec -T proxy nginx -v 2>&1)"
    expect:
      matches: '^200 nginx version: nginx/1\.30\.'
  - name: "Une page inconnue donne la page 404 de l'équipe (avec le code 404)"
    run: |-
      echo "$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/nulle-part) $(curl -s http://127.0.0.1:8090/nulle-part | grep -c 'Mémo')"
    expect:
      matches: '^404 [1-9]'
  - name: "/404.html n'est pas accessible directement"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/404.html
    expect:
      equals: "404"
  - name: "La configuration est valide (nginx -t)"
    run: |-
      docker compose exec -T proxy nginx -t 2>&1 | tail -n 1
    expect:
      contains: "test is successful"
hints:
  - "La configuration est montée sur /etc/nginx/conf.d/default.conf : elle remplace celle de l'image."
  - "Après un changement : docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload"
  - "« internal; » rend une adresse accessible seulement depuis nginx lui-même (error_page)."
---

Mets en place le point d'entrée de Mémo, dans `~/memo-nginx` :

```yaml
# compose.yaml
services:
  proxy:
    image: nginx:1.30.9-alpine
    volumes:
      - ./nginx/memo.conf:/etc/nginx/conf.d/default.conf:ro
      - ./site:/usr/share/nginx/html:ro
    ports:
      - "127.0.0.1:8090:80"
    restart: unless-stopped
```

Le site, et une page d'erreur à l'équipe :

```bash
mkdir -p ~/memo-nginx/nginx ~/memo-nginx/site/assets && cd ~/memo-nginx
cat > site/index.html <<'EOF'
<!doctype html><html lang="fr"><meta charset="utf-8"><title>Mémo</title>
<link rel="stylesheet" href="/assets/memo.css"><h1>Mémo</h1><p>Vos notes, toujours là.</p></html>
EOF
cat > site/404.html <<'EOF'
<!doctype html><html lang="fr"><meta charset="utf-8"><title>Introuvable - Mémo</title>
<h1>Cette page n'existe pas</h1><p>Retour à <a href="/">Mémo</a>.</p></html>
EOF
python3 -c "print('body { font-family: sans-serif; color: #222; }\n' * 200)" > site/assets/memo.css
```

Écris `nginx/memo.conf` (le serveur de la théorie, avec la page 404 de l'équipe), puis :

```bash
docker compose up -d
docker compose exec proxy nginx -t
curl -i http://127.0.0.1:8090/nulle-part
```
