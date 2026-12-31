---
title: Compter les notes
points: 30
checks:
  - name: "outils/infos.sh affiche « Notes : N », le vrai nombre de notes"
    run: |-
      annonce=$(./outils/infos.sh | grep -oE '^Notes : [0-9]+$'); reel=$(curl -s http://127.0.0.1:8097/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"); [ "$annonce" = "Notes : $reel" ] && echo juste || echo "affiché « ${annonce:-rien} », réel $reel"
    expect:
      equals: "juste"
  - name: "ShellCheck n'a rien à signaler"
    run: |-
      shellcheck -x outils/infos.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "Chaque note contient un champ \"texte\" : grep -o '\"texte\"' en compte les occurrences, wc -l les compte."
  - "Pas de ShellCheck ? sudo apt install -y shellcheck"
---

Ajoute quelques notes à Mémo :

```bash
for note in "Relancer le devis" "Réunion jeudi" "Commander du café"; do
  curl -s -o /dev/null -X POST -d "{\"texte\": \"$note\"}" http://127.0.0.1:8097/notes
done
curl -s http://127.0.0.1:8097/notes
```

Complète `outils/infos.sh` pour qu'il affiche aussi le nombre de notes, sur une ligne de cette forme exacte :

```text
Notes : 3
```

Range le résultat dans une variable (`nombre=$( … )`), puis affiche-la. Enfin, fais relire ton script :

```bash
cd ~/memo-bash
shellcheck outils/infos.sh && echo "ShellCheck : rien à signaler"
./outils/infos.sh
```
