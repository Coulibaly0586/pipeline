---
title: Essayer une idée, puis l'abandonner
points: 20
checks:
  - name: "La branche brouillon a existé (le reflog s'en souvient)"
    run: |-
      git reflog | grep -c "brouillon"
    expect:
      gt: 0
  - name: "Elle est supprimée"
    run: |-
      git rev-parse --verify -q refs/heads/brouillon
    expect:
      exit_code: 1
  - name: "Son idée n'est pas arrivée dans main"
    run: |-
      git show main:memo.py | grep -c "MAJUSCULES"
    expect:
      equals: "0"
hints:
  - "git branch -d refuse de supprimer une branche non fusionnée : c'est -D qui force."
---

Une idée douteuse : afficher les notes en majuscules. Essaie-la sur une branche jetable :

```bash
git switch -c brouillon
sed -i 's|print(f"{numero}. {note}")|print(f"{numero}. {note.upper()}")  # MAJUSCULES|' memo.py
python3 memo.py
git commit -am "Essai : notes en majuscules"
```

Finalement, non. Reviens sur `main` et supprime la branche :

```bash
git switch main
git branch -d brouillon      # refusé : la branche n'est pas fusionnée
git branch -D brouillon      # forcé : son commit n'est plus sur aucune branche
git lg
```

Le commit n'est pas effacé tout de suite : `git reflog` le montre encore, et `git branch brouillon <identifiant>` le ferait revivre.
