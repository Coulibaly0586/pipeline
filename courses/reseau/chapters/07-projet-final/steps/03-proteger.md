---
title: stats derrière le pare-feu
points: 35
checks:
  - name: "intrus ne joint pas stats : les paquets sont jetés"
    run: |-
      docker compose exec -T intrus nc -zv -w 3 10.10.2.20 8080 2>&1 || true
    expect:
      contains: "timed out"
  - name: "Les règles de stats laissent passer la boucle locale et le seul proxy"
    run: |-
      docker run --rm --network container:"$(docker compose ps -q stats)" --cap-add NET_ADMIN nicolaka/netshoot:v0.17 nft list ruleset | grep -cE 'iif "lo" accept|ip saddr 10.10.2.2 accept'
    expect:
      equals: "2"
  - name: "stats reste en bonne santé"
    run: |-
      docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q stats)"
    expect:
      equals: "healthy"
  - name: "Le proxy sert toujours stats"
    run: |-
      docker compose exec -T outils curl -s --cacert /certs/ca.crt https://stats.memo.lab/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "Les règles de Mémo s'adaptent presque telles quelles : même port, même proxy."
  - "Le healthcheck interroge 127.0.0.1 : sans la boucle locale, stats passe unhealthy."
---

Seul le proxy doit pouvoir joindre `stats`, comme Mémo. Les vérifications essaient depuis `intrus`, lisent les règles posées dans l'espace réseau de `stats`, et s'assurent que le service reste en bonne santé et servi par le proxy.

Une fois le projet validé, le corrigé s'affiche sous les étapes.
