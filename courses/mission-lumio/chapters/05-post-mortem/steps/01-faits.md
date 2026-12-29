---
title: Les faits
points: 50
checks:
  - name: "livrables/post-mortem.md a ses quatre premières sections"
    run: |-
      grep -cE '^## (Résumé|Chronologie|Impact|Cause racine)$' livrables/post-mortem.md
    expect:
      equals: "4"
  - name: "La chronologie a au moins 5 faits horodatés"
    run: |-
      sed -n '/^## Chronologie$/,/^## /p' livrables/post-mortem.md | grep -cE '^- [0-9]{2}:[0-9]{2} '
    expect:
      gt: 4
  - name: "Les notes en danger annoncées sont celles mises à l'abri"
    run: |-
      annonce=$(grep -oE '^Notes écrites pendant l.incident : [0-9]+' livrables/post-mortem.md | grep -oE '[0-9]+$'); reel=$(python3 -c "import json; print(len(json.load(open('livrables/notes-incident.json'))))"); [ -n "$annonce" ] && [ "$annonce" = "$reel" ] && echo "juste" || echo "annoncé ${annonce:-rien}, réel $reel"
    expect:
      equals: "juste"
  - name: "« Notes perdues : 0 », et c'est vrai"
    run: |-
      grep -qE '^Notes perdues : 0$' livrables/post-mortem.md && curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; t = {n['texte'] for n in json.load(sys.stdin)}; i = {n['texte'] for n in json.load(open('livrables/notes-incident.json'))}; print('vrai' if i <= t and len(t) >= 6 + len(i) else 'des notes manquent')"
    expect:
      equals: "vrai"
  - name: "La cause racine remonte jusqu'au volume"
    run: |-
      sed -n '/^## Cause racine$/,/^## /p' livrables/post-mortem.md | grep -ciE 'volume|point de montage'
    expect:
      gt: 0
hints:
  - "La chronologie se recopie de la main courante : c'est pour ça qu'on la tient pendant l'incident."
  - "Les deux lignes de chiffres s'écrivent exactement ainsi : « Notes écrites pendant l'incident : 2 » et « Notes perdues : 0 »."
---

Écris le post-mortem, `livrables/post-mortem.md`. D'abord les faits :

- `## Résumé` : trois lignes ;
- `## Chronologie` : les faits horodatés (`- HH:MM …`), de la mise en production à la correction ;
- `## Impact` : la durée, et ces deux lignes, exactement sous cette forme :

  ```text
  Notes écrites pendant l'incident : 2
  Notes perdues : 0
  ```

- `## Cause racine` : la chaîne des « pourquoi », jusqu'au système.

Les chiffres doivent être **les tiens** : ils sont confrontés à tes fichiers et à Mémo.
