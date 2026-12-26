---
title: La fonctionnalité
points: 35
checks:
  - name: "La branche modifier est publiée sur le dépôt distant"
    run: |-
      git ls-remote --heads origin modifier | grep -c "refs/heads/modifier"
    expect:
      equals: "1"
  - name: "Elle définit la fonction modifier"
    run: |-
      git show origin/modifier:memo.py | grep -c "def modifier("
    expect:
      gt: 0
  - name: "« python3 memo.py modifier 2 Réviser Docker » remplace la note 2, et rien d'autre"
    run: |-
      d=$(mktemp -d) && git show origin/modifier:memo.py > "$d/memo.py" && cd "$d" && python3 memo.py ajouter "Acheter du pain" > /dev/null && python3 memo.py ajouter "Réviser Git" > /dev/null && python3 memo.py ajouter "Pain de mie" > /dev/null && python3 memo.py modifier 2 Réviser Docker > /dev/null && python3 memo.py
    expect:
      equals: "1. Acheter du pain\n2. Réviser Docker\n3. Pain de mie"
  - name: "Un numéro qui n'existe pas est refusé, avec un code d'erreur"
    run: |-
      d=$(mktemp -d) && git show origin/modifier:memo.py > "$d/memo.py" && cd "$d" && python3 memo.py ajouter "Une note" > /dev/null && python3 memo.py modifier 9 Autre texte > /dev/null 2>&1; echo "code $?"
    expect:
      matches: "^code [1-9][0-9]*$"
  - name: "La branche apporte au moins deux commits à elle"
    run: |-
      git rev-list --count --no-merges origin/modifier --not $(git rev-list --first-parent origin/main)
    expect:
      gt: 1
hints:
  - "Le nouveau texte est tout ce qui suit le numéro : \" \".join(sys.argv[3:])."
  - "Pour un numéro inexistant, sys.exit(\"…\") affiche le message et sort avec le code 1 (comme supprimer)."
  - "Deux commits au moins : la fonction, puis la commande (ou un test, la documentation…)."
---

**Ce qui est attendu :**

- une branche **`modifier`**, partie de `main`, publiée sur le dépôt distant ;
- une fonction `modifier(numero, texte)` dans `memo.py` ;
- une commande `python3 memo.py modifier <numéro> <nouveau texte>` qui remplace le texte de cette note et laisse les autres intactes ;
- un **refus** (message et code d'erreur) pour un numéro qui n'existe pas ;
- au moins **deux commits**, chacun avec un message qui dit ce qu'il fait.
