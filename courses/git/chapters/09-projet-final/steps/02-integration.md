---
title: L'intégration
points: 35
checks:
  - name: "Le travail de Camille est sur le dépôt distant"
    run: |-
      git --git-dir="$HOME/depots/memo.git" log main --format=%s | grep -c "Ajouter la fonction derniere"
    expect:
      gt: 0
  - name: "main contient les deux fonctions : modifier et derniere"
    run: |-
      git show origin/main:memo.py | grep -cE "^def (modifier|derniere)\("
    expect:
      equals: "2"
  - name: "La branche est entrée dans main par un commit de fusion"
    run: |-
      git merge-base --is-ancestor origin/modifier origin/main && git log origin/main --merges --format=%s | grep -ci "modifier"
    expect:
      gt: 0
  - name: "Plus aucun marqueur de conflit, et un fichier Python valide"
    run: |-
      git show origin/main:memo.py | grep -cE '^(<<<<<<<|=======|>>>>>>>)'; git show origin/main:memo.py | python3 -c "import ast, sys; ast.parse(sys.stdin.read()); print('python ok')"
    expect:
      equals: "0\npython ok"
  - name: "Ton main local et le dépôt distant sont synchronisés"
    run: |-
      git fetch -q && git rev-list --left-right --count main...origin/main
    expect:
      matches: "^0\\s+0$"
hints:
  - "Lance le script de Camille (dans « Le contexte ») avant d'intégrer ta branche."
  - "Pendant le conflit, garde les deux fonctions : la sienne et la tienne, l'une après l'autre."
  - "Une fusion avec un commit, même si Git pouvait avancer main directement : git merge --no-ff (chapitre 8)."
---

**Ce qui est attendu :**

- le travail de Camille publié (lance son script avant ton intégration) ;
- ta branche `modifier` intégrée à `main` par un **commit de fusion** dont le message parle de la modification des notes, comme une pull request acceptée ;
- le conflit résolu : les **deux** fonctions présentes, plus aucun marqueur, un fichier qui reste du Python valide ;
- `main` publié sur le dépôt distant.
