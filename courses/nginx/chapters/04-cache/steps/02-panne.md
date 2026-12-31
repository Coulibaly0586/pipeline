---
title: Mémo est en panne, les notes restent lisibles
points: 40
checks:
  - name: "Les trois instances arrêtées : la liste des notes répond toujours (200, depuis le cache)"
    run: |-
      instances=$(docker compose ps --services | grep '^memo' | tr '\n' ' '); curl -s -o /dev/null http://127.0.0.1:8090/api/notes; sleep 6; docker compose stop $instances > /dev/null 2>&1; sleep 1; r=$(curl -s -D - -o /dev/null http://127.0.0.1:8090/api/notes | tr -d '\r' | grep -iE '^(HTTP/|x-cache-status:)' | awk '{print $2}' | tr '\n' ' '); docker compose start $instances > /dev/null 2>&1; sleep 5; echo "$r"
    expect:
      matches: '^200 (STALE|HIT|UPDATING) ?$'
  - name: "Le cache sert la réponse périmée en cas d'erreur (proxy_cache_use_stale)"
    run: |-
      grep -cE 'proxy_cache_use_stale .*error.*(http_502|timeout)' nginx/memo.conf
    expect:
      gt: 0
hints:
  - "Sans proxy_cache_use_stale, une réponse périmée n'est jamais servie : la panne donne une 502."
  - "Si toutes les instances de la vérification sont actives, rien de visible : c'est l'arrêt des trois qui montre le filet."
---

Fais du cache un **filet de sécurité** : si toute l'application tombe, la dernière liste de notes connue doit rester lisible, même périmée.

```bash
cd ~/memo-nginx
curl -s http://127.0.0.1:8090/api/notes > /dev/null; sleep 6
docker compose stop memo1 memo2 memo3
curl -si http://127.0.0.1:8090/api/notes | head -12
curl -s -o /dev/null -w "une écriture pendant la panne : %{http_code}\n" -X POST -d '{"texte": "x"}' http://127.0.0.1:8090/api/notes
docker compose start memo1 memo2 memo3
```

Pendant la panne, les lectures marchent (`STALE`), les écritures échouent : le site est passé en « lecture seule » plutôt qu'en panne totale.
