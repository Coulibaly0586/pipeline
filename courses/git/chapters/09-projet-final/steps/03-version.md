---
title: La version
points: 30
checks:
  - name: "Le tag v1.1.0 existe, il est annoté et publié"
    run: |-
      echo "$(git cat-file -t v1.1.0) $(git ls-remote --tags origin v1.1.0 | grep -c 'refs/tags/v1.1.0$')"
    expect:
      equals: "tag 1"
  - name: "Il marque un commit de main qui contient la commande modifier"
    run: |-
      git merge-base --is-ancestor "v1.1.0^{commit}" origin/main && git show "v1.1.0:memo.py" | grep -c "def modifier("
    expect:
      gt: 0
  - name: "Le code annonce la version 1.1.0"
    run: |-
      git show "v1.1.0:memo.py" | grep -c '^__version__ = "1.1.0"$'
    expect:
      equals: "1"
  - name: "Le CHANGELOG.md de la version décrit la 1.1.0 et la commande modifier"
    run: |-
      git show "v1.1.0:CHANGELOG.md" | grep -A6 "1\.1\.0" | grep -ci "modifi"
    expect:
      gt: 0
hints:
  - "Un tag annoté a un message : git tag -a … -m … (chapitre 8)."
  - "Un tag ne part pas avec git push : il faut le pousser lui-même."
  - "Le CHANGELOG le plus simple : un titre par version, et une ligne par changement."
---

**Ce qui est attendu :**

- `__version__ = "1.1.0"` dans `memo.py` ;
- un fichier **`CHANGELOG.md`** avec une section pour la 1.1.0 qui mentionne la commande `modifier` ;
- un **tag annoté** `v1.1.0` sur ce commit de `main`, publié sur le dépôt distant.

✔️ **Projet terminé.** Une fonctionnalité développée à part, intégrée malgré un conflit sans rien perdre, et livrée dans une version propre : c'est exactement ce que tu feras chaque semaine dans une équipe. Prochaine étape : le [cours Docker](/cours/docker-dca).
