---
title: Mémo en HTTPS
points: 40
checks:
  - name: "https://www.memo.lab répond, avec un certificat vérifié par ton AC"
    run: |-
      docker compose exec -T outils curl -s --cacert /certs/ca.crt https://www.memo.lab/sante
    expect:
      contains: '"statut": "ok"'
  - name: "HTTP renvoie vers HTTPS (301)"
    run: |-
      docker compose exec -T outils curl -s -o /dev/null -w '%{http_code} %{redirect_url}' http://www.memo.lab/sante
    expect:
      equals: "301 https://www.memo.lab/sante"
  - name: "L'en-tête HSTS est envoyé"
    run: |-
      docker compose exec -T outils curl -s --cacert /certs/ca.crt -o /dev/null -D - https://www.memo.lab/sante | grep -ci "^strict-transport-security"
    expect:
      equals: "1"
  - name: "La connexion se fait en TLS 1.3, et la chaîne est vérifiée"
    run: |-
      r=$(docker compose exec -T outils sh -c 'openssl s_client -connect www.memo.lab:443 -servername www.memo.lab -CAfile /certs/ca.crt < /dev/null 2> /dev/null'); echo "$r" | grep -q "TLSv1.3" && echo "$r" | grep -q "Verify return code: 0 (ok)" && echo "TLS 1.3, chaîne vérifiée"
    expect:
      equals: "TLS 1.3, chaîne vérifiée"
hints:
  - "« unable to get local issuer certificate » : curl ne connaît pas ton AC, il lui faut --cacert /certs/ca.crt."
  - "« wrong version number » : tu parles TLS au port 80, ou HTTP au port 443."
---

La nouvelle configuration du proxy : remplace tout `proxy/conf.d/memo.conf` par :

```nginx
server_tokens off;
resolver 127.0.0.11 valid=5s ipv6=off;

# Un nom inconnu : on ferme la connexion (HTTP) ou on refuse la poignée de main (TLS)
server {
    listen 80 default_server;
    server_name _;
    return 444;
}
server {
    listen 443 ssl default_server;
    server_name _;
    ssl_reject_handshake on;
}

# HTTP : on renvoie vers HTTPS
server {
    listen 80;
    server_name www.memo.lab api.memo.lab;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;
    server_name www.memo.lab api.memo.lab;

    ssl_certificate     /etc/nginx/tls/memo.crt;
    ssl_certificate_key /etc/nginx/tls/memo.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    add_header Strict-Transport-Security "max-age=31536000" always;

    location / {
        set $amont http://memo:8080;
        proxy_pass $amont;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 2s;
        proxy_read_timeout    2s;
    }
}
```

Le proxy reçoit **seulement** le certificat et la clé du serveur (jamais la clé de l'AC). Dans le service `proxy` de `compose.yaml`, ajoute aux `volumes:` :

```yaml
      - ./tls/memo.crt:/etc/nginx/tls/memo.crt:ro
      - ./tls/memo.key:/etc/nginx/tls/memo.key:ro
```

Le poste `outils` reçoit le certificat de l'AC, pour lui faire confiance. Dans le service `outils`, sous `dns: [10.10.1.53]` :

```yaml
    volumes:
      - ./tls/ca.crt:/certs/ca.crt:ro
```

```bash
cd ~/memo-reseau
docker compose up -d
docker compose exec proxy nginx -t
docker compose exec outils curl -v https://www.memo.lab/sante                       # refusé : AC inconnue
docker compose exec outils curl -v --cacert /certs/ca.crt https://www.memo.lab/sante
docker compose exec outils curl -sI http://www.memo.lab/sante                       # 301 vers https
docker compose exec outils sh -c 'openssl s_client -connect www.memo.lab:443 -servername www.memo.lab -CAfile /certs/ca.crt < /dev/null' | head -n 25
```

Lis la sortie de `s_client` : la chaîne (`depth=1` l'AC, `depth=0` le serveur), le protocole et le chiffrement négociés, et `Verify return code: 0 (ok)`.
