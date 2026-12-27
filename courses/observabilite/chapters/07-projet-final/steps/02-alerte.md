---
title: L'alerte
points: 35
checks:
  - name: "Prometheus a chargé l'alerte SondeEnEchec"
    run: |-
      curl -s "http://127.0.0.1:9090/api/v1/rules?type=alert" | grep -oE '"name":"SondeEnEchec"' | sort -u | wc -l
    expect:
      equals: "1"
  - name: "Ses tests unitaires passent (promtool test rules sondes.test.yml)"
    run: |-
      docker compose exec -T -w /etc/prometheus prometheus promtool test rules sondes.test.yml > /dev/null 2>&1 && echo "tests ok"
    expect:
      equals: "tests ok"
  - name: "Les tests vérifient vraiment que l'alerte se déclenche (exp_alerts non vide)"
    run: |-
      echo "$(grep -c 'alertname: SondeEnEchec' prometheus/sondes.test.yml) $(grep -A1 -E '^\s+exp_alerts:\s*$' prometheus/sondes.test.yml | grep -cE '^\s+- ')"
    expect:
      matches: "^[1-9][0-9]* [1-9][0-9]*$"
  - name: "Une vraie panne a déclenché l'e-mail SondeEnEchec, puis celui de résolution"
    run: |-
      curl -s "http://127.0.0.1:8025/api/v1/messages?limit=200" | python3 -c "import json, sys; m=json.load(sys.stdin)['messages']; print(sum('FIRING' in x['Subject'] and 'SondeEnEchec' in x['Subject'] for x in m) > 0, sum('RESOLVED' in x['Subject'] and 'SondeEnEchec' in x['Subject'] for x in m) > 0)"
    expect:
      equals: "True True"
hints:
  - "probe_success == 0 pendant 1 minute : expr, for, labels (severity) et annotations, comme MemoInjoignable (chapitre 5)."
  - "Le fichier de règles doit être listé dans rule_files de prometheus.yml."
  - "Pour la vraie panne : docker compose stop memo, attends l'e-mail dans Mailpit, puis docker compose start memo."
---

**Ce qui est attendu :**

- une alerte **`SondeEnEchec`** : une sonde du job `sondes` en échec depuis au moins une minute ;
- son fichier de tests, **`prometheus/sondes.test.yml`**, qui vérifie qu'elle se déclenche (et qui passe) ;
- la preuve par une vraie panne : arrête Mémo, attends l'e-mail **FIRING** dans Mailpit, redémarre-le, attends l'e-mail **RESOLVED**.
