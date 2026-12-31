## Pourquoi un cache devant l'application

La liste des notes est lue cent fois plus souvent qu'elle n'est modifiée. Chaque lecture coûte à Mémo : lire le fichier, fabriquer le JSON. Un **cache** dans nginx garde la réponse quelques secondes, et la sert lui-même : l'application ne voit qu'une requête sur cent.

```nginx
# au niveau http
proxy_cache_path /var/cache/nginx/memo levels=1:2 keys_zone=memo_cache:10m max_size=50m inactive=10m use_temp_path=off;

location = /api/notes {
    proxy_cache memo_cache;
    proxy_cache_valid 200 5s;                     # une réponse 200 est fraîche 5 secondes
    proxy_cache_lock on;                          # une seule requête à la fois remplit le cache
    add_header X-Cache-Status $upstream_cache_status always;
    # …
}
```

| `X-Cache-Status` | Sens |
|---|---|
| `MISS` | pas en cache : demandé à l'application |
| `HIT` | servi depuis le cache |
| `EXPIRED` | périmé : redemandé à l'application |
| `STALE` | périmé, mais servi quand même (l'application ne répond pas) |

Seuls les `GET` et `HEAD` sont mis en cache : un `POST` (ajouter une note) passe toujours.

## Le cache comme filet de sécurité

```nginx
proxy_cache_use_stale error timeout http_502 http_503 updating;
```

Si l'application ne répond plus, nginx sert la **dernière réponse connue**, même périmée. Les clients lisent leurs notes pendant la panne ; seules les écritures échouent. C'est souvent la différence entre « le site est en panne » et « le site est en lecture seule quelques minutes ».

## Le compromis

Un cache de 5 secondes, c'est une note ajoutée qui peut mettre jusqu'à 5 secondes à apparaître dans la liste. Pour une liste de notes, c'est acceptable ; pour un solde bancaire, non. La durée du cache est une décision **métier**, pas technique.
