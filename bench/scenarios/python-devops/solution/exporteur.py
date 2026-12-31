"""Exporteur Prometheus pour Mémo : mesure au moment de la collecte."""

import os
import time

import requests
from prometheus_client import start_http_server
from prometheus_client.core import REGISTRY, GaugeMetricFamily

URL = os.environ.get("MEMO_URL", "http://127.0.0.1:8098").rstrip("/")
PORT = int(os.environ.get("PORT", "9198"))


class CollecteurMemo:
    def collect(self):
        up = GaugeMetricFamily("memo_up", "1 si Mémo répond, 0 sinon.")
        try:
            debut = time.perf_counter()
            requests.get(f"{URL}/sante", timeout=5).raise_for_status()
            duree = time.perf_counter() - debut
            notes = requests.get(f"{URL}/notes", timeout=5).json()
        except requests.RequestException:
            up.add_metric([], 0)
            yield up
            return
        up.add_metric([], 1)
        yield up
        yield GaugeMetricFamily("memo_notes", "Nombre de notes enregistrées dans Mémo.", value=len(notes))
        yield GaugeMetricFamily("memo_sante_duree_secondes", "Temps de réponse de GET /sante, en secondes.", value=duree)


if __name__ == "__main__":
    REGISTRY.register(CollecteurMemo())
    start_http_server(PORT)
    while True:
        time.sleep(3600)
