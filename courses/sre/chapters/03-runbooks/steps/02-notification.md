---
title: La fiche arrive avec l'alerte
points: 35
checks:
  - name: "Une notification de MemoErreurs est arrivée avec son runbook"
    run: |-
      python3 -c "import json; print(any(x['alerte'] == 'MemoErreurs' and x['statut'] == 'firing' and x['runbook'] == 'runbooks/memo-erreurs.md' for x in map(json.loads, open('bipeur/notifications.jsonl'))))"
    expect:
      equals: "True"
  - name: "Mémo est revenu à la normale (mode chaos désactivé)"
    run: |-
      curl -s http://127.0.0.1:8080/chaos
    expect:
      contains: '"taux_erreur": 0.0'
hints:
  - "Le bipeur range le runbook_url de chaque alerte reçue, dans le champ runbook."
---

Une nouvelle panne : la notification, cette fois, dit où est la fiche.

```bash
cd ~/memo-sre
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos
./charge.sh 75
tail -n 2 bipeur/notifications.jsonl
```

Suis la fiche `runbooks/memo-erreurs.md`, étape par étape : le diagnostic, puis la remédiation. La première étape de remédiation suffit ici :

```bash
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
./charge.sh 60
```

Si une étape de la fiche t'a manqué ou t'a trompé, corrige la fiche **maintenant** : c'est le meilleur moment, et c'est ainsi qu'un runbook reste juste.
