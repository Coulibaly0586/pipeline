## Limiter le débit

Un script qui boucle, un robot trop pressé, une attaque par force brute : un seul client peut saturer l'application. `limit_req` limite le nombre de requêtes **par client** :

```nginx
# au niveau http (hors de server) : une zone de 10 Mo, 5 requêtes par seconde par adresse
limit_req_zone $binary_remote_addr zone=api:10m rate=5r/s;

location = /api/notes {
    limit_req zone=api burst=10 nodelay;   # une rafale de 10 tolérée, puis refus
    limit_req_status 429;                  # « Too Many Requests », plutôt que 503 par défaut
    # …
}
```

| Réglage | Sens |
|---|---|
| `rate=5r/s` | le débit moyen autorisé |
| `burst=10` | la rafale tolérée au-dessus du débit |
| `nodelay` | la rafale est servie tout de suite, au lieu d'être étalée |

> ⚠️ On ne limite **pas** l'adresse de santé (`/api/sante`) : les sondes de supervision et l'équilibreur de charge l'interrogent souvent, et une sonde refusée déclare l'application en panne.

## Refuser les requêtes trop grosses

Une note fait au plus 500 caractères : une requête de plusieurs mégaoctets n'est pas une note, c'est un abus. `client_max_body_size 1k;` la refuse avec un **413**, avant même qu'elle n'atteigne Mémo.

## Les en-têtes de sécurité, et le piège de l'héritage

```nginx
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
```

Le piège : un `add_header` dans une `location` **remplace** tous ceux hérités du `server`. La `location /assets/` qui ajoute son `Cache-Control` perd donc… les en-têtes de sécurité. La parade : un fichier inclus partout.

```nginx
# nginx/securite.inc
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
```

```nginx
location /assets/ {
    include /etc/nginx/conf.d/securite.inc;
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

## Ne pas afficher sa version

`server_tokens off;` : l'en-tête `Server` dit `nginx`, sans la version. Un attaquant qui cherche les serveurs vulnérables d'une version précise n'a plus l'information gratuitement.
