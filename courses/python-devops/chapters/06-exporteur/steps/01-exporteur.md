---
title: memo_up et memo_notes
points: 45
checks:
  - name: "prometheus-client 0.21.1 est figé dans requirements.txt, et installé"
    run: |-
      grep -cx 'prometheus-client==0.21.1' requirements.txt; .venv/bin/python -c "from importlib.metadata import version; print(version('prometheus-client'))"
    expect:
      matches: '^1\n0\.21\.1$'
  - name: "L'exporteur répond sur le port 9198 : memo_up vaut 1"
    run: |-
      curl -s http://127.0.0.1:9198/metrics | grep -E '^memo_up '
    expect:
      equals: "memo_up 1.0"
  - name: "memo_notes suit Mémo au moment de la collecte (une note ajoutée se voit aussitôt)"
    run: |-
      curl -s -o /dev/null -X POST -d '{"texte": "vue par l exporteur"}' http://127.0.0.1:8098/notes; reel=$(curl -s http://127.0.0.1:8098/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"); vu=$(curl -s http://127.0.0.1:9198/metrics | awk '/^memo_notes /{print int($2)}'); [ "$vu" = "$reel" ] && echo juste || echo "exporté ${vu:-rien}, réel $reel"
    expect:
      equals: "juste"
  - name: "Chaque métrique a son aide (# HELP)"
    run: |-
      curl -s http://127.0.0.1:9198/metrics | grep -cE '^# HELP memo_(up|notes) '
    expect:
      equals: "2"
hints:
  - "Lance-le en arrière-plan : nohup .venv/bin/python exporteur.py > exporteur.log 2>&1 &"
  - "Le port vient de PORT (défaut 9198), l'adresse de Mémo de MEMO_URL (défaut http://127.0.0.1:8098)."
  - "Une jauge avec une seule valeur : GaugeMetricFamily(\"memo_notes\", \"…\", value=len(notes))"
---

Écris `~/memo-py/exporteur.py`, un exporteur Prometheus pour Mémo, avec `prometheus_client` (à figer : `prometheus-client==0.21.1`) :

- il écoute sur le port `PORT` (9198 par défaut), et interroge Mémo à l'adresse `MEMO_URL` ;
- il expose `memo_up` (1 ou 0) et `memo_notes`, chacune avec son aide ;
- il mesure **au moment de la collecte** (un collecteur), pas dans une boucle.

```bash
cd ~/memo-py
.venv/bin/pip install -r requirements.txt
nohup .venv/bin/python exporteur.py > exporteur.log 2>&1 &
sleep 1
curl -s http://127.0.0.1:9198/metrics | grep memo_
```
