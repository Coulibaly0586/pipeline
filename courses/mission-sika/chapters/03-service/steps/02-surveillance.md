---
title: Les métriques et l'alerte
points: 60
checks:
  - name: "L'API compte ses décisions par type : sika_decisions_total{decision=\"bloquer\"} et {decision=\"laisser\"}"
    run: |-
      curl -sL http://127.0.0.1:8020/metrics | grep -cE '^sika_decisions_total\{decision="(bloquer|laisser)"\} [0-9]'
    expect:
      equals: "2"
  - name: "sika_modele_version donne la version servie (celle du champion)"
    run: |-
      c=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])" 2> /dev/null); v=$(curl -sL http://127.0.0.1:8020/metrics | sed -n 's/^sika_modele_version \([0-9]*\)\(\.0\)\{0,1\}$/\1/p'); [ -n "$v" ] && [ "$v" = "$c" ] && echo "version servie $v" || echo "sika_modele_version=$v, champion=$c"
    expect:
      matches: '^version servie [0-9]+$'
  - name: "Prometheus (127.0.0.1:9097) collecte l'API : up{job=\"sika-api\"} vaut 1"
    run: |-
      curl -s -G http://127.0.0.1:9097/api/v1/query --data-urlencode 'query=up{job="sika-api"}' | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 'aucune cible sika-api')"
    expect:
      equals: "1"
  - name: "Une règle d'alerte sur le taux de blocage est chargée, sans erreur"
    run: |-
      curl -s http://127.0.0.1:9097/api/v1/rules | python3 -c "
      import json, sys
      regles = [r for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'] if r.get('type') == 'alerting']
      ok = [r['name'] for r in regles if 'sika_decisions_total' in r['query'] and 'bloquer' in r['query'] and r.get('health') == 'ok']
      print('règle chargée' if ok else f'aucune règle saine sur sika_decisions_total et bloquer ({len(regles)} règles)')"
    expect:
      equals: "règle chargée"
  - name: "La journée ordinaire est passée par l'API : au moins 3 000 décisions au journal"
    run: |-
      grep -c '"JR[0-9]' journal/decisions.jsonl
    expect:
      gt: 2999
hints:
  - "prometheus_client : un Counter(\"sika_decisions_total\", \"...\", [\"decision\"]), incrémenté avec .labels(decision).inc() ; app.mount(\"/metrics\", make_asgi_app())."
  - "Une seule ligne sika_decisions_total : toutes les décisions sont du même type. Envoie le lot de la journée (outils/envoyer_lot.py donnees/lot_jour.csv) : il y a des deux."
  - "Cible absente ou « down » : la cible est api:8000, le nom du service dans le réseau de Compose, pas 127.0.0.1:8020. Et metrics_path: /metrics/, avec la barre finale, évite une redirection."
  - "Le taux de blocage : sum(rate(sika_decisions_total{decision=\"bloquer\"}[10m])) / sum(rate(sika_decisions_total[10m]))."
---

Ajoute à l'API trois métriques Prometheus :

- `sika_decisions_total`, un compteur avec l'étiquette `decision` (`bloquer` ou `laisser`) ;
- `sika_modele_version`, une jauge : la version servie (elle change au rechargement) ;
- un histogramme des scores, et un de la durée de notation : tu choisis leurs noms (préfixe `sika_`).

Puis un service `prometheus` dans `compose.yaml` (image `prom/prometheus:v3.17.0`, publié sur `127.0.0.1:9097`), configuré par `observabilite/prometheus.yml` (le job s'appelle `sika-api`) et une règle d'alerte dans `observabilite/alertes.yml` : le **taux de blocage** sur 10 minutes dépasse 5 %, la limite du service client.

```bash
cd ~/sika
docker compose up -d --build --wait
python3 outils/envoyer_lot.py donnees/lot_jour.csv     # si ce n'est pas déjà fait
```

Vérifie dans l'interface de Prometheus (http://127.0.0.1:9097, onglets « Status > Targets » puis « Alerts ») que la cible est « up » et la règle chargée. Tape la requête du taux de blocage dans l'onglet « Query » : elle doit donner à peu près le taux annoncé par `envoyer_lot.py`.

Commite.
