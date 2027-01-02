---
title: La vraie performance, et l'alerte
points: 70
imprevu: true
checks:
  - name: "Le lot de la campagne est passé par l'API : au moins 3 000 décisions au journal"
    run: |-
      grep -c '"CP[0-9]' journal/decisions.jsonl
    expect:
      gt: 2999
  - name: "La journée ordinaire, jugée avec le modèle qui l'a notée : rappel mesuré, pas d'alerte (code 0)"
    run: |-
      v=$(grep -m1 '"JR[0-9]' journal/decisions.jsonl | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); o=$(docker compose run --rm -T --no-deps outils python entrainement/performance_reelle.py --issues donnees/issues_lot_jour.csv --version "$v" 2> /dev/null); c=$?; echo "code $c | $(grep -ci 'rappel' <<< "$o") rappel"
    expect:
      matches: '^code 0 \| [1-9][0-9]* rappel$'
  - name: "La campagne, jugée avec le modèle qui l'a notée : ALERTE, le rappel passe sous 45 % (code 1)"
    run: |-
      v=$(grep -m1 '"CP[0-9]' journal/decisions.jsonl | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); o=$(docker compose run --rm -T --no-deps outils python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv --version "$v" 2> /dev/null); c=$?; echo "code $c | $(grep -c 'ALERTE' <<< "$o") alerte"
    expect:
      matches: '^code 1 \| [1-9][0-9]* alerte$'
hints:
  - "Le rapprochement : les lignes du journal et le fichier d'issues, reliés par id_transaction. Une transaction notée plusieurs fois (un lot renvoyé) : la dernière décision fait foi."
  - "--version N : ne garder que les décisions de cette version. C'est ce qui permet de comparer l'ancien et le nouveau modèle sur le même lot, même après avoir tout renvoyé."
  - "Le rappel : parmi les transactions frauduleuses du lot, la part que le modèle a bloquée. Sous 0,45 (l'exigence d'Awa, --rappel-min) : afficher ALERTE et sortir avec le code 1."
---

Deux semaines ont passé. L'équipe fraude t'envoie les issues de la journée ordinaire (`donnees/issues_lot_jour.csv`), et t'alerte : une **campagne d'hameçonnage** est en cours, de faux SMS invitent les clients à « confirmer leur compte » dans l'application. Les transactions de la campagne sont dans `donnees/lot_campagne.csv`, et leurs issues, connues après les réclamations, dans `donnees/issues_lot_campagne.csv`.

Écris `entrainement/performance_reelle.py` :

```bash
docker compose run --rm outils python entrainement/performance_reelle.py --issues donnees/issues_lot_jour.csv
docker compose run --rm outils python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv --version 1
```

| Élément | Attendu |
|---|---|
| Entrées | le journal (`--journal`, `journal/decisions.jsonl` par défaut), un fichier d'issues (`--issues`), et en option `--version` (ne garder que les décisions de cette version) |
| Rapprochement | par `id_transaction` ; pour une transaction notée plusieurs fois, la dernière décision |
| Affichage | le nombre de transactions rapprochées, le **rappel**, le nombre de fraudes manquées et leur **montant en F CFA**, le nombre de blocages à tort |
| Alerte | si le rappel passe sous `--rappel-min` (0,45 par défaut, l'exigence d'Awa) : une ligne `ALERTE : …`, code de sortie 1 |

Puis :

1. juge la journée ordinaire : le rappel doit être au-dessus de 45 %, pas d'alerte ;
2. envoie le lot de la campagne à l'API, comme la plateforme l'a fait pendant ces deux semaines (`python3 outils/envoyer_lot.py donnees/lot_campagne.csv`), et regarde le taux de blocage : a-t-il bougé ?
3. juge la campagne : combien de fraudes sont passées, pour combien de F CFA ?

Note les chiffres (rappel, montant perdu) : ils iront dans le compte rendu d'Awa.

> Le taux de blocage n'a presque pas bougé, et pourtant le modèle rate la majorité des fraudes : c'est pour cela que l'alerte Prometheus (indirecte) ne suffit pas, et qu'il faut mesurer le rappel (direct) dès que les issues arrivent.
