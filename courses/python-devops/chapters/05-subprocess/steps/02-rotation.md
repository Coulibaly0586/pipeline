---
title: Ne garder que les plus récentes
points: 35
checks:
  - name: "--garder 2 : il ne reste que les 2 archives les plus récentes"
    run: |-
      d=$(mktemp -d); for j in 3 2 1; do touch -d "$j days ago" "$d/memo-ancienne-$j.tar.gz"; done; .venv/bin/python memoctl.py sauvegarder --dossier "$d" --garder 2 > /dev/null 2>&1; echo "$(ls "$d" | wc -l) $(ls "$d" | grep -c 'ancienne-1') $(ls "$d" | grep -c 'ancienne-[23]')"; rm -rf "$d"
    expect:
      equals: "2 1 0"
  - name: "Sans --garder : rien n'est supprimé"
    run: |-
      d=$(mktemp -d); for j in 3 2 1; do touch -d "$j days ago" "$d/memo-ancienne-$j.tar.gz"; done; .venv/bin/python memoctl.py sauvegarder --dossier "$d" > /dev/null 2>&1; ls "$d" | wc -l; rm -rf "$d"
    expect:
      equals: "4"
  - name: "Les autres fichiers du dossier ne sont jamais touchés"
    run: |-
      d=$(mktemp -d); touch -d "5 days ago" "$d/important.txt"; for j in 3 2 1; do touch -d "$j days ago" "$d/memo-ancienne-$j.tar.gz"; done; .venv/bin/python memoctl.py sauvegarder --dossier "$d" --garder 1 > /dev/null 2>&1; test -e "$d/important.txt" && echo "intact"; rm -rf "$d"
    expect:
      equals: "intact"
hints:
  - "sorted(dossier.glob(\"memo-*.tar.gz\"), key=lambda p: p.stat().st_mtime, reverse=True)[garder:] : celles à supprimer."
  - "Le motif memo-*.tar.gz protège les autres fichiers du dossier."
---

Ajoute l'option `--garder N` à `sauvegarder` : après la nouvelle archive, on ne garde que les **N plus récentes** (`memo-*.tar.gz`), les autres sont supprimées. Sans `--garder`, rien n'est supprimé.

```bash
cd ~/memo-py
for i in 1 2 3; do .venv/bin/python memoctl.py sauvegarder; sleep 1; done
ls sauvegardes/
.venv/bin/python memoctl.py sauvegarder --garder 2
ls sauvegardes/
```

Une rotation qui supprime trop large (`*` au lieu de `memo-*.tar.gz`) efface un jour le fichier qu'il ne fallait pas : le motif est une sécurité.
