---
title: Les décisions du modèle dans Prometheus
points: 50
checks:
  - name: "L'API expose le nombre de décisions par type (kori_predictions_total)"
    run: |-
      curl -s -X POST -H 'Content-Type: application/json' -d '{"age": 45, "ville": "Bouak\u00e9", "secteur_activite": "Transport", "revenu_mensuel_fcfa": 180000, "montant_pret_fcfa": 400000, "duree_mois": 12, "prets_anterieurs": 1, "groupe_solidaire": "Non"}' http://127.0.0.1:8010/predire > /dev/null; curl -sL http://127.0.0.1:8010/metrics | grep -cE '^kori_predictions_total\{decision="(accord|refus)"\}'
    expect:
      gt: 0
  - name: "kori_modele_version donne la version servie"
    run: |-
      m=$(curl -sL http://127.0.0.1:8010/metrics | sed -n 's/^kori_modele_version \([0-9]*\)\.0$/\1/p'); s=$(curl -s http://127.0.0.1:8010/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); [ -n "$m" ] && [ "$m" = "$s" ] && echo "v$m" || echo "métrique : '$m', API : v$s"
    expect:
      matches: '^v[0-9]+$'
  - name: "Prometheus (127.0.0.1:9095) collecte l'API : up{job=\"kori-api\"} vaut 1"
    run: |-
      curl -s http://127.0.0.1:9095/api/v1/query --data-urlencode 'query=up{job="kori-api"}' | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 'aucune cible kori-api')"
    expect:
      equals: "1"
  - name: "La règle d'alerte KoriTauxDeRefusEleve est chargée, sans erreur"
    run: |-
      curl -s http://127.0.0.1:9095/api/v1/rules | python3 -c "import json, sys; print([r['health'] for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'] if r['name'] == 'KoriTauxDeRefusEleve'])"
    expect:
      equals: "['ok']"
hints:
  - "/metrics répond par une redirection vers /metrics/ : curl -L la suit, Prometheus aussi (ou metrics_path: /metrics/)."
  - "La cible est down : dans le réseau Compose, l'API s'appelle api:8000, pas 127.0.0.1:8010."
  - "Aucune règle : rule_files doit donner le chemin vu dans le conteneur (/etc/prometheus/alertes.yml)."
---

Ajoute les métriques à l'API. Dans `api/requirements.txt`, une ligne de plus :

```text
prometheus-client==0.27.0
```

Dans `api/service.py`, ajoute `import time` et l'import de prometheus_client en haut du fichier :

```python
import time

from prometheus_client import Counter, Gauge, Histogram, make_asgi_app
```

Déclare les métriques sous `JOURNAL = ...` :

```python
PREDICTIONS = Counter("kori_predictions_total", "Prédictions servies, par décision", ["decision"])
LATENCE = Histogram("kori_prediction_secondes", "Durée d'une prédiction")
VERSION = Gauge("kori_modele_version", "Version du modèle servi")
```

Puis, à trois endroits :

- à la fin de `charger()` : `VERSION.set(int(version))` ;
- juste après `app = FastAPI(...)` : `app.mount("/metrics", make_asgi_app())` ;
- dans `predire()` : `debut = time.perf_counter()` en première ligne, et après le calcul de `decision` :

```python
    PREDICTIONS.labels(decision).inc()
    LATENCE.observe(time.perf_counter() - debut)
```

La configuration de Prometheus, `observabilite/prometheus.yml` :

```yaml
global:
  scrape_interval: 10s
  evaluation_interval: 10s

rule_files:
  - /etc/prometheus/alertes.yml

scrape_configs:
  - job_name: kori-api
    metrics_path: /metrics/
    static_configs:
      - targets: ["api:8000"]
```

La règle d'alerte, `observabilite/alertes.yml` :

```yaml
groups:
  - name: kori
    rules:
      - alert: KoriTauxDeRefusEleve
        # Plus d'une demande sur cinq refusée : le modèle, ou les clients, ont changé
        expr: sum(rate(kori_predictions_total{decision="refus"}[5m])) / sum(rate(kori_predictions_total[5m])) > 0.2
        for: 2m
        labels:
          severity: ticket
        annotations:
          summary: "Taux de refus à {{ $value | humanizePercentage }} : vérifier la dérive des données"
```

Et le service `prometheus` dans `compose.yaml`, après `api` :

```yaml
  prometheus:
    image: prom/prometheus:v3.17.0
    volumes:
      - ./observabilite:/etc/prometheus:ro
    ports:
      - "127.0.0.1:9095:9090"
    depends_on:
      - api
```

```bash
cd ~/kori
docker compose up -d --build --wait
python3 envoyer_lot.py donnees/lot_normal.csv
curl -sL http://127.0.0.1:8010/metrics | grep '^kori_'
```

Environ 15 % de refus. Envoie maintenant les demandes de la saison sèche, et regarde la part de refus dans Prometheus (http://127.0.0.1:9095, par le tunnel SSH) :

```bash
python3 envoyer_lot.py donnees/lot_saison_seche.csv
curl -s http://127.0.0.1:9095/api/v1/query \
  --data-urlencode 'query=sum(rate(kori_predictions_total{decision="refus"}[5m])) / sum(rate(kori_predictions_total[5m]))'
```

Le taux de refus monte : le modèle réagit à quelque chose. Les clients ont-ils changé, ou le modèle s'est-il trompé ? L'étape suivante le mesure.
