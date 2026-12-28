---
title: Le post-mortem de l'exercice
points: 35
checks:
  - name: "postmortem-stats.md a les sept sections"
    run: |-
      n=$(grep -cE '^## (Résumé|Impact|Chronologie|Cause racine|Ce qui a bien marché|Ce qui a moins bien marché|Actions)$' incident/postmortem-stats.md); echo "$n sections"
    expect:
      equals: "7 sections"
  - name: "La durée annoncée correspond à celle de l'alerte StatsErreurs (à 2 minutes près)"
    run: |-
      python3 -c "
      import json, re
      from datetime import datetime
      n = [x for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'StatsErreurs' and x['statut'] == 'resolved']
      lire = lambda s: datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S')
      vraie = (lire(n[-1]['fin']) - lire(n[-1]['debut'])).total_seconds() / 60
      annoncee = int(re.search(r'^Durée : (\d+) min', open('incident/postmortem-stats.md').read(), re.M).group(1))
      print('juste' if abs(annoncee - vraie) <= 2 else f'{annoncee} min annoncées, {vraie:.0f} min mesurées')"
    expect:
      equals: "juste"
  - name: "Au moins deux actions, chacune avec une personne et une échéance"
    run: |-
      sed -n '/^## Actions$/,$p' incident/postmortem-stats.md | grep -E '^\|' | grep -vE '^\| *(Action|-)' | awk -F'|' 'NF >= 5 && $3 ~ /[[:alpha:]]/ && $4 ~ /[0-9]/' | wc -l
    expect:
      gt: 1
hints:
  - "La durée : de debut à fin, dans la dernière notification resolved de StatsErreurs."
---

Écris le post-mortem de l'exercice, `incident/postmortem-stats.md`, sur le modèle du chapitre 5 : les sept sections, la durée mesurée de l'alerte, et des actions avec une personne et une échéance.

Une fois le projet validé, le corrigé s'affiche sous les étapes.
