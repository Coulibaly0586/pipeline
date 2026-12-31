## Plusieurs instances, une seule adresse

Une seule instance de Mémo, c'est un seul processeur et une seule panne possible. On en lance plusieurs, et nginx **répartit** les requêtes entre elles :

```nginx
upstream memo {
    server memo1:8080 max_fails=2 fail_timeout=10s;
    server memo2:8080 max_fails=2 fail_timeout=10s;
    server memo3:8080 max_fails=2 fail_timeout=10s;
}

server {
    listen 80;
    location /api/ {
        proxy_pass http://memo/;                          # le / final retire /api/ du chemin
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_next_upstream error timeout http_502 http_503;
        add_header X-Upstream $upstream_addr always;      # quelle instance a répondu (pour les tests)
    }
}
```

| Méthode | Choix de l'instance |
|---|---|
| (par défaut) tourniquet | chacune à son tour |
| `least_conn` | celle qui a le moins de connexions en cours : utile quand les requêtes durent longtemps |
| `ip_hash` | toujours la même pour un même client : utile pour une application qui garde des sessions en mémoire |

## Les en-têtes transmis

Derrière un proxy, l'application voit toutes les requêtes venir… du proxy. Sans `X-Forwarded-For`, ses journaux et ses limites par adresse ne servent à rien. `Host` garde le nom demandé par le client, `X-Forwarded-Proto` dit si c'était du HTTPS.

## Écarter une instance en panne

nginx fait une détection **passive** : si une instance échoue `max_fails` fois en `fail_timeout`, il l'écarte pendant `fail_timeout`, puis la réessaie. Et `proxy_next_upstream` rejoue la requête échouée sur **une autre** instance : le client ne voit rien.

> ⚠️ `proxy_next_upstream` ne rejoue par défaut que les requêtes **idempotentes** (GET, HEAD…). Un POST n'est pas rejoué : l'instance a peut-être déjà enregistré la note, la rejouer créerait un doublon.

## Une application avec un état

Mémo garde ses notes dans un fichier. Trois instances qui ont chacune leur fichier donnent trois listes différentes : ici, elles partagent le **même volume**. C'est acceptable pour un laboratoire ; en production, l'état va dans une base de données que toutes les instances partagent, et les instances deviennent **sans état** (*stateless*), interchangeables.
