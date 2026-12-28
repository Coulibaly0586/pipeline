---
title: Résumé, impact et chronologie
points: 40
checks:
  - name: "postmortem.md a les sept sections"
    run: |-
      n=$(grep -cE '^## (Résumé|Impact|Chronologie|Cause racine|Ce qui a bien marché|Ce qui a moins bien marché|Actions)$' incident/postmortem.md); echo "$n sections"
    expect:
      equals: "7 sections"
  - name: "La durée annoncée correspond à celle de l'alerte (à 2 minutes près)"
    run: |-
      python3 -c "
      import json, re
      from datetime import datetime
      n = [x for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'MemoErreurs']
      fin = [x for x in n if x['statut'] == 'resolved'][-1]
      lire = lambda s: datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S')
      vraie = (lire(fin['fin']) - lire(fin['debut'])).total_seconds() / 60
      annoncee = int(re.search(r'^Durée : (\d+) min', open('incident/postmortem.md').read(), re.M).group(1))
      print('juste' if abs(annoncee - vraie) <= 2 else f'{annoncee} min annoncées, {vraie:.0f} min mesurées')"
    expect:
      equals: "juste"
  - name: "L'impact est chiffré : requêtes en erreur et part du budget"
    run: |-
      echo "$(grep -cE '^Requêtes en erreur : [0-9]+' incident/postmortem.md) $(grep -cE '^Budget d.erreur consommé : [0-9]+([,.][0-9]+)? ?%' incident/postmortem.md)"
    expect:
      equals: "1 1"
  - name: "La chronologie reprend celle du journal (au moins cinq faits horodatés)"
    run: |-
      grep -cE '^- [0-2][0-9]:[0-5][0-9] ' incident/postmortem.md
    expect:
      gt: 4
hints:
  - "La durée de l'alerte : de startsAt (debut) à endsAt (fin), dans la notification resolved du bipeur."
  - "Les requêtes en erreur : increase() sur une fenêtre qui couvre l'incident."
---

Les chiffres de l'incident, d'abord. La **durée** de l'alerte, depuis le bipeur :

```bash
cd ~/memo-sre
python3 -c "
import json
from datetime import datetime
n = [x for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'MemoErreurs' and x['statut'] == 'resolved']
lire = lambda s: datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S')
print('Début', n[-1]['debut'][:16], 'Fin', n[-1]['fin'][:16], 'Durée', round((lire(n[-1]['fin']) - lire(n[-1]['debut'])).total_seconds() / 60), 'min')"
```

Les **requêtes en erreur**, depuis Prometheus (sur les 15 dernières minutes, qui couvrent l'incident) :

```bash
curl -sG http://127.0.0.1:9090/api/v1/query \
  --data-urlencode 'query=round(sum(increase(memo_http_requests_total{job="memo", code=~"5.."}[15m])))' \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['result'][0]['value'][1])"
```

Puis le post-mortem, `incident/postmortem.md`, avec tes chiffres et la chronologie de ton journal. Le **budget** : avec 100 000 requêtes par mois et un objectif de 99,5 %, il est de 500 requêtes en erreur ; la part consommée est donc `erreurs / 500`.

```markdown
# Post-mortem : Mémo renvoie des erreurs (28/12)

## Résumé
Pendant 4 minutes, la moitié des requêtes de Mémo ont échoué : le mode chaos, activé pour un test, était resté actif. Il a été désactivé en suivant la fiche memo-erreurs.

## Impact
Durée : 4 min
Requêtes en erreur : 150
Budget d'erreur consommé : 30 %
Utilisateurs touchés : tous ceux qui ont lu ou écrit une note pendant l'incident.

## Chronologie
- 14:02 Alerte MemoErreurs reçue par l'astreinte.
- 14:04 Incident déclaré, SEV1.
- 14:06 Le mode chaos est actif (taux d'erreur 0,5).
- 14:07 Mode chaos désactivé (fiche memo-erreurs).
- 14:09 Alerte résolue.

## Cause racine

## Ce qui a bien marché

## Ce qui a moins bien marché

## Actions
```

Les quatre dernières sections se remplissent à l'étape suivante.
