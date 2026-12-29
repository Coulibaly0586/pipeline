---
title: Les deux alertes
points: 60
checks:
  - name: "Les règles sont valides (promtool check rules)"
    run: |-
      docker compose exec -T prometheus promtool check rules /etc/prometheus/alertes.yml
    expect:
      contains: "SUCCESS"
  - name: "Prometheus a chargé MemoIndisponible et MemoNotesDisparues"
    run: |-
      curl -s http://127.0.0.1:9096/api/v1/rules | python3 -c "import json, sys; print(' '.join(sorted(r['name'] for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'])))"
    expect:
      equals: "MemoIndisponible MemoNotesDisparues"
  - name: "Chacune attend 1 minute, porte severity=critique et un résumé"
    run: |-
      curl -s http://127.0.0.1:9096/api/v1/rules | python3 -c "import json, sys; r = [x for g in json.load(sys.stdin)['data']['groups'] for x in g['rules']]; print(sum(x.get('duration') == 60 and x['labels'].get('severity') == 'critique' and bool(x['annotations'].get('summary')) for x in r))"
    expect:
      equals: "2"
  - name: "Aucune des deux ne se déclenche aujourd'hui : tout va bien"
    run: |-
      curl -s http://127.0.0.1:9096/api/v1/rules | python3 -c "import json, sys; print(' '.join(sorted(r['name'] + '=' + r['state'] for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'])))"
    expect:
      equals: "MemoIndisponible=inactive MemoNotesDisparues=inactive"
hints:
  - "rule_files: [alertes.yml] dans prometheus.yml : le chemin est relatif au fichier de configuration."
  - "Le nombre de notes a baissé : memo_notes < max_over_time(memo_notes[1h])"
  - "Pas de {{ $value }} dans le résumé : un texte fixe se teste plus simplement (étape suivante)."
---

Écris les deux alertes de la théorie dans `~/lumio/prometheus/alertes.yml`, dans un groupe `memo` :

- `MemoIndisponible` : Mémo injoignable depuis 1 minute ;
- `MemoNotesDisparues` : le nombre de notes a baissé par rapport à son maximum de la dernière heure, depuis 1 minute ;
- toutes deux avec le label `severity: critique` et une annotation `summary` (un texte fixe, qui dit quoi faire en premier).

Fais-les charger par Prometheus, puis vérifie :

```bash
cd ~/lumio
docker compose exec prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose restart prometheus
```

Dans l'interface (http://127.0.0.1:9096/alerts), les deux alertes apparaissent, **inactives** : c'est l'état attendu un jour normal.
