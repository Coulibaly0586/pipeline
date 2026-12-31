## Des journaux qu'on peut lire avec un programme

Le format par défaut de nginx (`combined`) se lit à l'œil, mais mal avec un programme : on découpe des lignes à coups d'espaces et de guillemets. En **JSON**, chaque ligne est un objet, que Loki, Elasticsearch ou un simple script lisent sans effort.

```nginx
# au niveau http
log_format json escape=json '{'
  '"date":"$time_iso8601",'
  '"client":"$remote_addr",'
  '"requete":"$request",'
  '"statut":$status,'
  '"duree":$request_time,'
  '"amont":"$upstream_addr",'
  '"duree_amont":"$upstream_response_time",'
  '"cache":"$upstream_cache_status"'
'}';

server {
    access_log /var/log/nginx/access.log json;
    # …
}
```

| Champ | Ce qu'il dit |
|---|---|
| `duree` (`$request_time`) | le temps total vu par le client |
| `duree_amont` (`$upstream_response_time`) | le temps de l'application : si `duree` est grand et `duree_amont` petit, c'est le réseau ou le client qui est lent |
| `amont` | l'instance qui a répondu : une instance lente se repère tout de suite |

Dans l'image officielle, `/var/log/nginx/access.log` est un lien vers la sortie standard : `docker compose logs proxy` affiche les journaux.

## Les compteurs de nginx

```nginx
location = /nginx_status {
    stub_status;
    allow 127.0.0.1;       # seulement depuis le conteneur lui-même (ou un exporteur à côté)
    deny all;
}
```

```text
Active connections: 3
server accepts handled requests
 1052 1052 4398
Reading: 0 Writing: 1 Waiting: 2
```

C'est ce qu'interroge `nginx-prometheus-exporter` pour alimenter Prometheus. Ces compteurs ne doivent pas être publics : `allow` puis `deny all`.
