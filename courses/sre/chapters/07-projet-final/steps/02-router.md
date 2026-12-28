---
title: La bonne astreinte, et l'exercice de panne
points: 35
checks:
  - name: "StatsErreurs a sonné sur le canal stats, puis s'est résolue"
    run: |-
      python3 -c "import json; n=[x for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'StatsErreurs']; print([x['statut'] for x in n if x['canal'] == 'stats'][-2:])"
    expect:
      equals: "['firing', 'resolved']"
  - name: "Les alertes de stats n'ont jamais réveillé l'astreinte de Mémo"
    run: |-
      python3 -c "import json; print(sorted({x['canal'] for x in map(json.loads, open('bipeur/notifications.jsonl')) if (x['alerte'] or '').startswith('Stats')}))"
    expect:
      equals: "['stats']"
  - name: "Pendant l'exercice, Mémo n'a pas sonné"
    run: |-
      python3 -c "
      import json
      n = list(map(json.loads, open('bipeur/notifications.jsonl')))
      debut = min(x['recu'] for x in n if x['alerte'] == 'StatsErreurs')
      print([x['alerte'] for x in n if x['recu'] >= debut and (x['alerte'] or '').startswith('Memo') and x['statut'] == 'firing'])"
    expect:
      equals: "[]"
  - name: "stats est revenu à la normale (mode chaos désactivé)"
    run: |-
      curl -s http://127.0.0.1:8081/chaos
    expect:
      contains: '"taux_erreur": 0.0'
hints:
  - "La route de l'équipe stats passe avant la route severity=\"critique\" ; à l'intérieur, c'est le label equipe qui compte."
  - "Sans trafic, pas de taux d'erreur : un charge.sh vers le port 8081 pendant la panne."
---

Route les alertes de l'équipe `stats` vers son canal, puis mène un **exercice de panne** : le mode chaos de `stats` en erreur, du trafic, et la panne réglée en suivant ta fiche, jusqu'à la résolution de l'alerte.

Les vérifications lisent les notifications du bipeur : `StatsErreurs` doit avoir sonné **et** s'être résolue sur le canal `stats`, et nulle part ailleurs.
