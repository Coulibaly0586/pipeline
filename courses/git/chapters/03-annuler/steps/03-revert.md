---
title: Annuler un commit déjà partagé
points: 35
checks:
  - name: "Le mauvais commit est toujours dans l'historique"
    run: |-
      git log --format=%s | grep -c "Ranger le carnet dans /tmp"
    expect:
      gt: 0
  - name: "Un commit de revert l'annule"
    run: |-
      git log --format=%s | grep -c '^Revert "Ranger le carnet dans /tmp"'
    expect:
      gt: 0
  - name: "Le carnet est revenu à sa place"
    run: |-
      grep -c "/tmp/notes.txt" memo.py
    expect:
      equals: "0"
hints:
  - "git revert HEAD crée un commit qui fait exactement l'inverse du dernier."
  - "--no-edit garde le message proposé : Revert \"…\""
---

Un collègue a « rangé » le carnet dans `/tmp`, et le commit est déjà partagé. Reproduis l'erreur :

```bash
sed -i 's|CARNET = Path("notes.txt")|CARNET = Path("/tmp/notes.txt")|' memo.py
git commit -am "Ranger le carnet dans /tmp"
```

Mauvaise idée : `/tmp` est vidé au redémarrage, toutes les notes seraient perdues. Le commit étant partagé, on ne réécrit pas l'historique : on l'**annule par un nouveau commit**.

```bash
git revert HEAD --no-edit
git lg                     # le commit et son revert, l'un après l'autre
grep CARNET memo.py        # de nouveau notes.txt
```

Pour finir, découvre le filet de sécurité :

```bash
git reflog                 # chaque position de HEAD, même après un reset
```

> 💡 `git revert` fonctionne sur n'importe quel commit, pas seulement le dernier : `git revert <identifiant>`.
