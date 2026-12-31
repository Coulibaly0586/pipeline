## Tester, puis recharger

Une faute dans la configuration de nginx, et le serveur refuse de redémarrer : le site est coupé. Deux commandes à connaître par cœur :

```bash
docker compose exec proxy nginx -t          # teste la configuration, sans rien changer
docker compose exec proxy nginx -s reload   # la recharge, sans couper les connexions en cours
```

Au rechargement, nginx démarre de nouveaux processus avec la nouvelle configuration, et laisse les anciens finir leurs requêtes : **aucune coupure**. Et si la nouvelle configuration est fausse, il garde l'ancienne. On ne fait **jamais** `restart` pour un changement de configuration.

## Un site statique

```nginx
server {
    listen 80;
    root /usr/share/nginx/html;

    location / {
        try_files $uri $uri/ =404;          # le fichier, sinon le dossier, sinon une 404
    }

    error_page 404 /404.html;               # une page d'erreur à soi
    location = /404.html { internal; }      # accessible seulement comme page d'erreur
}
```

## Faire garder les fichiers par le navigateur

Les fichiers qui ne changent pas (images, CSS, JavaScript **versionnés**, comme `app.3f9c2e.js`) peuvent être gardés longtemps par le navigateur : il ne les redemande plus.

```nginx
location /assets/ {
    expires 30d;                                    # Cache-Control: max-age=2592000
    add_header Cache-Control "public, immutable";
}
```

La page HTML, elle, ne doit **pas** être gardée longtemps : c'est elle qui pointe vers les nouveaux fichiers après une mise en production.

## Compresser

```nginx
gzip on;
gzip_types text/css application/javascript application/json image/svg+xml;
gzip_min_length 256;
```

Le texte se compresse très bien (souvent 70 à 80 % de moins), les images JPEG ou PNG pas du tout : on ne compresse que ce qui en vaut la peine. `text/html` est toujours compressé quand `gzip` est actif.
