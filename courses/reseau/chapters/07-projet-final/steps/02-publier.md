---
title: stats en HTTPS
points: 35
checks:
  - name: "https://stats.memo.lab sert stats (version stats-1.0), certificat vérifié"
    run: |-
      docker compose exec -T outils curl -s --cacert /certs/ca.crt https://stats.memo.lab/sante
    expect:
      contains: '"version": "stats-1.0"'
  - name: "Le proxy présente le certificat de stats pour ce nom (SNI)"
    run: |-
      docker compose exec -T outils sh -c 'openssl s_client -connect stats.memo.lab:443 -servername stats.memo.lab < /dev/null 2> /dev/null | openssl x509 -noout -ext subjectAltName' | tail -n 1 | tr -d ' '
    expect:
      equals: "DNS:stats.memo.lab"
  - name: "HTTP renvoie vers HTTPS, et HSTS est envoyé"
    run: |-
      r=$(docker compose exec -T outils curl -s -o /dev/null -w '%{http_code} %{redirect_url}' http://stats.memo.lab/sante); h=$(docker compose exec -T outils curl -s --cacert /certs/ca.crt -o /dev/null -D - https://stats.memo.lab/sante | grep -ci "^strict-transport-security"); echo "$r $h"
    expect:
      equals: "301 https://stats.memo.lab/sante 1"
  - name: "www.memo.lab sert toujours Mémo (et pas stats)"
    run: |-
      docker compose exec -T outils curl -s --cacert /certs/ca.crt https://www.memo.lab/sante
    expect:
      contains: '"version": "2.0.0"'
hints:
  - "Un fichier par site dans proxy/conf.d/ : nginx les lit tous."
  - "Le proxy ne reçoit que stats.crt et stats.key, comme pour Mémo, jamais ca.key."
  - "proxy_pass vers stats:8080 : le proxy résout le nom du service par le DNS de Docker, dans le réseau back."
---

Publie `stats` par le proxy, avec son propre certificat, aux mêmes exigences que Mémo (chapitre 5).

Les vérifications interrogent le proxy depuis `outils`, en HTTP et en HTTPS, et lisent le certificat qu'il présente quand on lui demande `stats.memo.lab`.
