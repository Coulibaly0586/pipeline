---
title: Les cinq pourquoi et les actions
points: 40
checks:
  - name: "La cause racine remonte au moins quatre « pourquoi »"
    run: |-
      sed -n '/^## Cause racine$/,/^## /p' incident/postmortem.md | grep -ci "pourquoi"
    expect:
      gt: 3
  - name: "Ce qui a bien et moins bien marché est rempli"
    run: |-
      for s in "Ce qui a bien marché" "Ce qui a moins bien marché"; do n=$(sed -n "/^## $s\$/,/^## /p" incident/postmortem.md | grep -cE '^- .{10,}'); [ "$n" -gt 0 ] || echo "vide : $s"; done; echo "fin"
    expect:
      equals: "fin"
  - name: "Au moins trois actions, chacune avec une personne et une échéance"
    run: |-
      sed -n '/^## Actions$/,$p' incident/postmortem.md | grep -E '^\|' | grep -vE '^\| *(Action|-)' | awk -F'|' 'NF >= 5 && $3 ~ /[[:alpha:]]/ && $4 ~ /[0-9]/' | wc -l
    expect:
      gt: 2
hints:
  - "Chaque « pourquoi » s'écrit sur sa ligne, dans la section Cause racine."
  - "Le tableau des actions : | Action | Responsable | Échéance |, puis une ligne par action."
---

Termine `incident/postmortem.md` : les quatre dernières sections, à la place des titres vides.

```markdown
## Cause racine
- Mémo renvoyait des erreurs. Pourquoi ?
- Le mode chaos était actif en production. Pourquoi ?
- Il avait été activé pour un test, et jamais désactivé. Pourquoi ?
- Rien ne signale qu'il est actif. Pourquoi ?
- Le mode chaos n'a ni durée limite, ni métrique, ni alerte.

## Ce qui a bien marché
- L'alerte MemoErreurs a sonné en moins d'une minute, sur le bon canal.
- La fiche memo-erreurs donnait le bon diagnostic et la bonne remédiation.

## Ce qui a moins bien marché
- Rien n'indiquait que le mode chaos était actif : il a fallu y penser.
- Le message d'état est parti plusieurs minutes après la déclaration.

## Actions
| Action | Responsable | Échéance |
|---|---|---|
| Le mode chaos s'arrête seul au bout de 15 minutes | Camille | 2027-01-15 |
| Une métrique memo_chaos_actif, et une alerte MemoChaosActif (avertissement) | Malik | 2027-01-10 |
| Un modèle de message d'état prêt à remplir, dans les runbooks | Camille | 2027-01-08 |
```

Adapte-les à **ton** incident : ce que tu as vu, ce qui t'a manqué. Relis enfin le document avec un œil « sans reproche » : s'il contient un nom dans la cause, reformule en système (« rien n'empêchait… »).
