---
title: La fonctionnalité
points: 35
checks:
  - name: "La branche recherche est publiée sur le dépôt distant"
    run: |-
      git ls-remote --heads origin recherche | grep -c "refs/heads/recherche"
    expect:
      equals: "1"
  - name: "Elle définit la fonction rechercher"
    run: |-
      git show origin/recherche:memo.py | grep -c "def rechercher("
    expect:
      gt: 0
  - name: "« python3 memo.py rechercher pain » n'affiche que les notes qui contiennent « pain »"
    run: |-
      d=$(mktemp -d) && git show origin/recherche:memo.py > "$d/memo.py" && cd "$d" && python3 memo.py ajouter "Acheter du pain" > /dev/null && python3 memo.py ajouter "Réviser Git" > /dev/null && python3 memo.py ajouter "Pain de mie" > /dev/null && python3 memo.py rechercher pain
    expect:
      matches: "^1\\. Acheter du pain\\n3\\. Pain de mie$"
  - name: "La branche apporte au moins deux commits à elle"
    run: |-
      git rev-list --count --no-merges origin/recherche --not $(git rev-list --first-parent origin/main)
    expect:
      gt: 1
hints:
  - "La recherche ignore la casse : « pain » trouve aussi « Pain de mie » (lower())."
  - "Garde la numérotation de lister : la note 3 reste la note 3 dans les résultats."
  - "Deux commits au moins : la fonction, puis la commande (ou un test, la documentation…)."
---

**Ce qui est attendu :**

- une branche **`recherche`**, partie de `main`, publiée sur le dépôt distant ;
- une fonction `rechercher(mot)` dans `memo.py` ;
- une commande `python3 memo.py rechercher <mot>` qui affiche les notes contenant le mot, **sans tenir compte des majuscules**, numérotées comme dans la liste complète (`1. …`) ;
- au moins **deux commits**, chacun avec un message qui dit ce qu'il fait.
