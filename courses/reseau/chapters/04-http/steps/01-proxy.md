---
title: nginx devant Mémo
points: 40
checks:
  - name: "La configuration de nginx est valide"
    run: |-
      docker compose exec -T proxy nginx -t 2>&1
    expect:
      contains: "syntax is ok"
  - name: "www.memo.lab répond, par le proxy"
    run: |-
      docker compose exec -T outils curl -skL http://www.memo.lab/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Un nom inconnu n'obtient aucune réponse (444)"
    run: |-
      docker compose exec -T outils curl -s -o /dev/null -w '%{http_code}' -H 'Host: autre.example' http://10.10.1.10/sante || true
    expect:
      equals: "000"
  - name: "nginx ne dévoile pas sa version"
    run: |-
      docker compose exec -T outils curl -skL -o /dev/null -D - http://www.memo.lab/sante | grep -i "^server:" | tail -n 1 | tr -d '\r' | tr 'A-Z' 'a-z'
    expect:
      equals: "server: nginx"
hints:
  - "docker compose exec proxy nginx -t : nginx dit quelle ligne pose problème."
  - "444 est un code propre à nginx : il ferme la connexion sans rien répondre (curl affiche 000)."
---

La configuration du proxy, `proxy/conf.d/memo.conf` :

```bash
cd ~/memo-reseau && mkdir -p proxy/conf.d
```

```nginx
server_tokens off;    # pas de numéro de version dans l'en-tête Server

# Le DNS de Docker : les noms des services sont relus toutes les 5 secondes
resolver 127.0.0.11 valid=5s ipv6=off;

# Un nom inconnu : on ferme la connexion sans répondre
server {
    listen 80 default_server;
    server_name _;
    return 444;
}

server {
    listen 80;
    server_name www.memo.lab api.memo.lab;

    location / {
        set $amont http://memo:8080;    # une variable : nginx résout le nom à chaque requête
        proxy_pass $amont;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 2s;
        proxy_read_timeout    2s;    # au-delà : 504
    }
}
```

Le dossier remplace la configuration par défaut de l'image. Dans le service `proxy` de `compose.yaml`, sous `image:` :

```yaml
    volumes:
      - ./proxy/conf.d:/etc/nginx/conf.d:ro
```

```bash
docker compose up -d proxy
docker compose exec proxy nginx -t
docker compose exec outils curl -v http://www.memo.lab/sante
docker compose exec outils curl -v -H 'Host: autre.example' http://10.10.1.10/sante     # Empty reply from server
```

Dans la sortie de `curl -v`, les lignes `>` sont la requête, les lignes `<` la réponse. Le proxy a choisi le bon `server` grâce à l'en-tête `Host`.

Pourquoi `resolver` et la variable `$amont` ? Avec `proxy_pass http://memo:8080;` écrit en dur, nginx résout `memo` **une seule fois**, au démarrage, et garde l'adresse pour toujours. Avec des conteneurs, dont l'adresse peut changer à chaque recréation, il faut le faire relire le DNS.
