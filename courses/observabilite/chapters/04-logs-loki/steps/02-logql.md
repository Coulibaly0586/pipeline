---
title: Retrouver les erreurs avec LogQL
points: 35
checks:
  - name: "Loki retrouve des erreurs 500 de Mémo en décodant le JSON"
    run: |-
      curl -sG http://127.0.0.1:3100/loki/api/v1/query --data-urlencode 'query=sum(count_over_time({service="memo"} | json | code >= 500 [7d]))' | python3 -c "import json,sys; r=json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 0)"
    expect:
      gt: 0
  - name: "Le fichier requetes.logql garde tes requêtes"
    run: |-
      grep -c -e "| json" -e "count_over_time" requetes.logql
    expect:
      gt: 1
hints:
  - "| json transforme chaque champ du JSON en étiquette filtrable : code, route, duree_ms…"
  - "Dans Grafana, le bouton « Split » d'Explore met métriques et logs côte à côte."
---

Provoque des erreurs, avec du trafic :

```bash
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos
./charge.sh 200
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
```

Dans Grafana, **Explore**, source **Loki**, essaie ces requêtes une par une :

```logql
{service="memo"}
{service="memo"} |= "chaos"
{service="memo"} | json | code >= 500
{service="memo"} | json | duree_ms > 100
sum by (route) (count_over_time({service="memo"} | json | code >= 500 [5m]))
```

Garde les plus utiles dans un fichier `requetes.logql` :

```logql
# Les erreurs serveur de Mémo, ligne par ligne
{service="memo"} | json | code >= 500

# Le nombre d'erreurs par route sur 5 minutes (une métrique tirée des logs)
sum by (route) (count_over_time({service="memo"} | json | code >= 500 [5m]))
```

> 💡 C'est le geste qui sert le plus en incident : la courbe des erreurs monte dans le tableau de bord, et les logs disent **lesquelles**, sur quelle route, avec quel message.
