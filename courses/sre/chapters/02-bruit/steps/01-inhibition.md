---
title: Une panne, une seule notification
points: 40
checks:
  - name: "Alertmanager a une règle d'inhibition : MemoErreurs fait taire MemoLent"
    run: |-
      curl -s http://127.0.0.1:9093/api/v2/status | python3 -c "import json, sys; c=json.load(sys.stdin)['config']['original']; print('MemoErreurs' in c.split('inhibit_rules:')[1] and 'MemoLent' in c.split('inhibit_rules:')[1] if 'inhibit_rules:' in c else False)"
    expect:
      equals: "True"
  - name: "inhibition.txt montre MemoLent étouffée (suppressed) par MemoErreurs"
    run: |-
      grep -cE "MemoLent.*suppressed" inhibition.txt
    expect:
      gt: 0
  - name: "Pendant cette panne, MemoLent n'a sonné nulle part"
    run: |-
      python3 -c "
      import json
      n = [json.loads(l) for l in open('bipeur/notifications.jsonl')]
      debut = max(x['recu'] for x in n if x['alerte'] == 'MemoErreurs' and x['statut'] == 'firing')
      print([x['canal'] for x in n if x['alerte'] == 'MemoLent' and x['statut'] == 'firing' and x['recu'] >= debut])"
    expect:
      equals: "[]"
hints:
  - "Alertmanager relit sa configuration au redémarrage : docker compose restart alertmanager."
  - "L'état d'une alerte se lit dans l'API : GET /api/v2/alerts, champ status.state."
---

Ajoute la règle d'inhibition à la fin de `alertmanager/alertmanager.yml` :

```yaml
inhibit_rules:
  - source_matchers: ['alertname="MemoErreurs"']
    target_matchers: ['alertname="MemoLent"']
```

```bash
cd ~/memo-sre
docker compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
docker compose restart alertmanager
```

Une panne qui fait les deux : d'abord des erreurs, puis la lenteur s'y ajoute.

```bash
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos                     # la panne commence…
./charge.sh 50                                                                             # … MemoErreurs sonne
curl -s -X POST -d '{"taux_erreur": 0.3, "latence_ms": 800}' http://127.0.0.1:8080/chaos   # … puis la lenteur arrive
./charge.sh 60
```

> ⚠️ Une inhibition n'étouffe que les alertes qui sonnent **après** leur source. Si le symptôme (`MemoLent`) sonne avant la cause (`MemoErreurs`), sa notification est déjà partie. C'est pourquoi on donne souvent aux alertes de symptôme un `for` plus long qu'aux alertes de cause.

Pendant que la panne dure, regarde l'état des alertes dans Alertmanager, et garde-le dans `inhibition.txt` :

```bash
curl -s http://127.0.0.1:9093/api/v2/alerts | python3 -c "
import json, sys
for a in json.load(sys.stdin):
    print(a['labels']['alertname'], a['status']['state'], 'étouffée par', a['status']['inhibitedBy'] or '-')
" | tee inhibition.txt
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
./charge.sh 60
```

`MemoErreurs` est `active` : elle a sonné. `MemoLent` est `suppressed` : elle existe, mais personne n'a été dérangé deux fois pour la même panne.
