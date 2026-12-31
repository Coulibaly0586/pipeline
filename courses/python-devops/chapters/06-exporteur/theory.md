## Pourquoi un exporteur

Prometheus collecte des métriques en interrogeant des adresses `/metrics`. Quand une application ne les expose pas elle-même (une base de données, un équipement réseau, ou une API dont on n'a pas le code), on écrit un **exporteur** : un petit programme qui interroge l'application, et traduit ce qu'il voit en métriques. Il en existe des centaines (`node_exporter`, `postgres_exporter`, `blackbox_exporter`), et beaucoup sont écrits en Python ou en Go.

## Le format des métriques

```text
# HELP memo_up 1 si Mémo répond, 0 sinon.
# TYPE memo_up gauge
memo_up 1.0
# HELP memo_notes Nombre de notes enregistrées dans Mémo.
# TYPE memo_notes gauge
memo_notes 12.0
```

Une **jauge** (*gauge*) monte et descend (un nombre de notes) ; un **compteur** (*counter*) ne fait que monter (un nombre de requêtes).

## Mesurer au moment de la collecte

La tentation : une boucle qui interroge Mémo toutes les 10 secondes et met à jour des variables. Mais alors Prometheus lit une valeur **périmée**, et l'exporteur travaille même quand personne ne le lit. La bonne pratique pour un exporteur : mesurer **quand Prometheus demande**, avec un *collecteur* :

```python
from prometheus_client import start_http_server
from prometheus_client.core import GaugeMetricFamily, REGISTRY

class CollecteurMemo:
    def collect(self):
        up = GaugeMetricFamily("memo_up", "1 si Mémo répond, 0 sinon.")
        try:
            notes = requests.get(f"{URL}/notes", timeout=5).json()
            up.add_metric([], 1)
            yield GaugeMetricFamily("memo_notes", "Nombre de notes.", value=len(notes))
        except requests.RequestException:
            up.add_metric([], 0)
        yield up

REGISTRY.register(CollecteurMemo())
start_http_server(9198)
```

Règle d'or : **l'exporteur ne plante jamais** parce que l'application est en panne. Il le **dit** : `memo_up 0`. C'est cette métrique qui déclenchera l'alerte.
