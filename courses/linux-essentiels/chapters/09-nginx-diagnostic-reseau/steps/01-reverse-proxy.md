---
title: Publier Mémo derrière nginx
points: 45
checks:
  - name: "Mémo répond sur le port 80, via nginx"
    run: |-
      curl -s http://localhost/sante
    expect:
      contains: '"utilisateur": "memo"'
  - name: "C'est bien nginx qui répond"
    run: |-
      curl -sI http://localhost/sante | grep -i '^server:'
    expect:
      contains: "nginx"
  - name: "Le site memo est activé, le site par défaut retiré"
    run: |-
      ls /etc/nginx/sites-enabled/ | paste -sd' '
    expect:
      equals: "memo"
  - name: "Les requêtes de Mémo ont leur propre journal"
    run: |-
      grep -c 'GET /sante' /var/log/nginx/memo.access.log
    expect:
      gt: 0
hints:
  - "Toujours sudo nginx -t avant sudo systemctl reload nginx : une erreur de syntaxe est signalée sans couper le site."
  - "Une 502 Bad Gateway : nginx fonctionne, mais Mémo ne répond pas (systemctl status memo)."
---

Crée `/etc/nginx/sites-available/memo` :

```nginx
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;

    access_log /var/log/nginx/memo.access.log;
    error_log  /var/log/nginx/memo.error.log;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
sudo nano /etc/nginx/sites-available/memo
sudo ln -s /etc/nginx/sites-available/memo /etc/nginx/sites-enabled/memo
sudo rm /etc/nginx/sites-enabled/default        # le lien seulement : le fichier reste dans sites-available
sudo nginx -t && sudo systemctl reload nginx
curl -s http://localhost/sante; echo
curl -sI http://localhost/sante
```
