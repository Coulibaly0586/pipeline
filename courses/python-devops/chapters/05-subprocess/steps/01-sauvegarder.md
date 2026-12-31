---
title: Sauvegarder avec tar
points: 45
checks:
  - name: "sauvegarder crée une archive valide qui contient notes.json"
    run: |-
      d=$(mktemp -d); .venv/bin/python memoctl.py sauvegarder --dossier "$d" > /dev/null 2>&1; a=$(ls "$d"/memo-*.tar.gz 2> /dev/null | head -n 1); tar -tzf "$a" 2> /dev/null | grep -c 'notes.json$'; rm -rf "$d"
    expect:
      equals: "1"
  - name: "Il lance tar avec subprocess, en liste d'arguments, sans shell=True"
    run: |-
      echo "$(grep -c 'subprocess.run' memoctl.py) $(grep -c 'shell=True' memoctl.py)"
    expect:
      matches: '^[1-9][0-9]* 0$'
  - name: "Un nom de dossier piégé n'exécute rien (pas d'injection de commande)"
    run: |-
      d=$(mktemp -d); cd "$d" && "$OLDPWD/.venv/bin/python" "$OLDPWD/memoctl.py" sauvegarder --donnees "$OLDPWD/data" --dossier 'x;touch PIRATE;' > /dev/null 2>&1; [ -e PIRATE ] && echo "commande injectée !" || echo "inoffensif"; cd "$OLDPWD"; rm -rf "$d"
    expect:
      equals: "inoffensif"
  - name: "Des données introuvables : code 1, un message, pas de trace"
    run: |-
      d=$(mktemp -d); erreur=$(.venv/bin/python memoctl.py sauvegarder --donnees /nulle/part --dossier "$d" 2>&1 > /dev/null); code=$?; rm -rf "$d"; echo "code=$code trace=$(grep -c Traceback <<< "$erreur")"
    expect:
      equals: "code=1 trace=0"
hints:
  - "subprocess.run([\"tar\", \"-czf\", str(archive), \"-C\", str(donnees.parent), donnees.name], check=True, capture_output=True, text=True)"
  - "Vérifie que le dossier des données existe avant de lancer tar, ou attrape subprocess.CalledProcessError dans main()."
---

Ajoute la sous-commande `sauvegarder`, qui archive le dossier des données de Mémo :

- `--donnees` : le dossier à sauvegarder (par défaut `data`) ;
- `--dossier` : où ranger l'archive (par défaut `sauvegardes`) ;
- l'archive s'appelle `memo-<date>-<heure>.tar.gz` et contient `notes.json` ;
- `tar` est lancé avec `subprocess.run`, **en liste d'arguments, sans shell** ;
- un échec (données introuvables, `tar` en erreur) : un message clair et le code 1.

```bash
cd ~/memo-py
.venv/bin/python memoctl.py sauvegarder && ls -l sauvegardes/
tar -tzf "$(ls -t sauvegardes/memo-*.tar.gz | head -n 1)"
.venv/bin/python memoctl.py sauvegarder --donnees /nulle/part; echo "code : $?"
```
