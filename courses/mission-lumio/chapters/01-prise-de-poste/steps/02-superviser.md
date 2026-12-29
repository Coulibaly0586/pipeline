---
title: Voir Mémo
points: 60
checks:
  - name: "La configuration de Prometheus est valide (promtool)"
    run: |-
      docker compose exec -T prometheus promtool check config /etc/prometheus/prometheus.yml
    expect:
      contains: "SUCCESS"
  - name: "Prometheus joint Mémo : up{job=\"memo\"} vaut 1"
    run: |-
      curl -sG http://127.0.0.1:9096/api/v1/query --data-urlencode 'query=up{job="memo"}' | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 'aucune cible memo')"
    expect:
      equals: "1"
  - name: "Le nombre de notes vu par Prometheus est celui de l'API"
    run: |-
      vu=$(curl -sG http://127.0.0.1:9096/api/v1/query --data-urlencode 'query=memo_notes{job="memo"}' | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 'rien')"); reel=$(curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"); [ "$vu" = "$reel" ] && echo "identique" || echo "Prometheus : $vu, API : $reel"
    expect:
      equals: "identique"
  - name: "Prometheus n'est publié que sur 127.0.0.1:9096"
    run: |-
      docker compose port prometheus 9090
    expect:
      equals: "127.0.0.1:9096"
hints:
  - "Dans le réseau du projet Compose, Mémo s'appelle memo : la cible est memo:8080."
  - "L'image prom/prometheus lit /etc/prometheus/prometheus.yml : monte ton dossier prometheus/ à cet endroit."
  - "Après un changement de configuration : docker compose restart prometheus."
  - "Les séries mettent un intervalle de collecte à arriver : attends quelques secondes avant de vérifier."
---

Ajoute Prometheus **au projet Compose** de `~/lumio` :

- l'image `prom/prometheus:v3.16.0` (la version des cours Observabilité et SRE) ;
- sa configuration dans `~/lumio/prometheus/prometheus.yml`, montée dans le conteneur ;
- une collecte toutes les **5 secondes** (et une évaluation des règles au même rythme) ;
- un job `memo` qui collecte Mémo ;
- son interface publiée sur `127.0.0.1:9096` **seulement**.

Puis vérifie que les chiffres sont les vrais :

```bash
cd ~/lumio
docker compose up -d
curl -sG http://127.0.0.1:9096/api/v1/query --data-urlencode 'query=memo_notes' | python3 -m json.tool
curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)), 'notes')"
```

L'interface de Prometheus est sur http://127.0.0.1:9096 : essaie `up` et `memo_notes` dans l'onglet *Graph*.
