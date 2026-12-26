---
title: Publier la version 1.0.0
points: 30
checks:
  - name: "Le tag v1.0.0 existe et il est annoté"
    run: |-
      git cat-file -t v1.0.0
    expect:
      equals: "tag"
  - name: "Il marque un commit de main"
    run: |-
      git merge-base --is-ancestor "v1.0.0^{commit}" main
  - name: "Il est publié sur le dépôt distant"
    run: |-
      git ls-remote --tags origin v1.0.0
    expect:
      contains: "refs/tags/v1.0.0"
hints:
  - "Sans -a (ou -m), git tag crée un tag léger, sans auteur ni message."
  - "git push n'envoie pas les tags : git push origin v1.0.0"
---

Marque la version, avec un tag **annoté** :

```bash
git tag -a v1.0.0 -m "Mémo 1.0.0 : ajouter, lister, supprimer, rechercher, exporter"
git tag
git show v1.0.0            # l'auteur et le message du tag, puis le commit
git push origin v1.0.0
git ls-remote --tags origin
```

Sur GitHub, un tag poussé peut devenir une *release*, et déclencher la publication d'une image Docker (cours CI/CD, chapitre 5).
