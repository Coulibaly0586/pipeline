---
title: Une maintenance, sous silence
points: 40
checks:
  - name: "Un silence sur MemoInjoignable a été posé, avec un auteur et une raison"
    run: |-
      curl -s http://127.0.0.1:9093/api/v2/silences | python3 -c "import json, sys; print(any(m['name'] == 'alertname' and m['value'] == 'MemoInjoignable' and s['createdBy'].strip() and 'maintenance' in s['comment'].lower() for s in json.load(sys.stdin) for m in s['matchers']))"
    expect:
      equals: "True"
  - name: "Mémo a bien été arrêté plus de 30 secondes pendant la maintenance (alerte silencieuse)"
    run: |-
      grep -cE "MemoInjoignable.*suppressed" maintenance.txt
    expect:
      gt: 0
  - name: "MemoInjoignable n'a sonné nulle part pendant la maintenance"
    run: |-
      python3 -c "import json; print([x['canal'] for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'MemoInjoignable' and x['statut'] == 'firing'])"
    expect:
      equals: "[]"
  - name: "Mémo est revenu"
    run: |-
      curl -s http://127.0.0.1:8080/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "amtool tourne dans le conteneur alertmanager ; --alertmanager.url=http://127.0.0.1:9093."
  - "Une valeur qui contient des espaces se met entre guillemets : --comment=\"maintenance du disque\"."
---

Une maintenance prévue : Mémo sera arrêté une minute. Avant de toucher à quoi que ce soit, on prévient l'astreinte… en posant un **silence** de 10 minutes, signé et expliqué.

```bash
cd ~/memo-sre
docker compose exec alertmanager amtool --alertmanager.url=http://127.0.0.1:9093 silence add \
  alertname=MemoInjoignable --duration=10m --author="$(whoami)" --comment="maintenance planifiée de Mémo"
docker compose exec alertmanager amtool --alertmanager.url=http://127.0.0.1:9093 silence query
```

La maintenance : Mémo est arrêté plus longtemps que le `for: 30s` de l'alerte, qui se déclenche… sans réveiller personne.

```bash
docker compose stop memo
sleep 50
curl -s http://127.0.0.1:9093/api/v2/alerts | python3 -c "
import json, sys
for a in json.load(sys.stdin):
    print(a['labels']['alertname'], a['status']['state'], 'silence', a['status']['silencedBy'] or '-')
" | tee maintenance.txt
docker compose start memo
```

Une fois la maintenance finie, on **lève** le silence plutôt que d'attendre qu'il expire : une vraie panne, dans les minutes qui suivent, doit sonner.

```bash
docker compose exec alertmanager amtool --alertmanager.url=http://127.0.0.1:9093 silence expire \
  $(docker compose exec -T alertmanager amtool --alertmanager.url=http://127.0.0.1:9093 silence query -q alertname=MemoInjoignable)
```
