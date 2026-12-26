---
title: Ajouter des étiquettes à la collecte
points: 20
checks:
  - name: "Les séries de Mémo portent le label environnement=\"lab\""
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=count(up{job="memo",environnement="lab"})'
    expect:
      matches: "\"value\":\\[[0-9.]+,\"1\"\\]"
  - name: "La configuration de Prometheus est valide (promtool)"
    run: |-
      docker compose exec -T prometheus promtool check config /etc/prometheus/prometheus.yml
hints:
  - "Les labels de static_configs s'ajoutent à toutes les séries de la cible."
  - "docker compose restart prometheus relit la configuration."
---

Plusieurs environnements (lab, préproduction, production) peuvent remonter les mêmes métriques. Un label ajouté **à la collecte** permet de les distinguer. Dans `prometheus/prometheus.yml`, complète la cible :

```yaml
  - job_name: memo
    static_configs:
      - targets: ["memo:8080"]
        labels:
          environnement: lab
```

Vérifie la configuration avec `promtool`, fourni dans l'image de Prometheus, puis recharge :

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
docker compose restart prometheus
```

Dans Prometheus, la requête `up{environnement="lab"}` renvoie maintenant la cible de Mémo.
