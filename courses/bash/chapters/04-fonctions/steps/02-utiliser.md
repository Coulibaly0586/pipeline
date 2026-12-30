---
title: Les scripts utilisent la bibliothèque
points: 40
checks:
  - name: "verifier.sh et ajouter.sh chargent la bibliothèque depuis leur propre dossier"
    run: |-
      grep -lE 'source "\$\(dirname "\$0"\)/lib\.sh"|\. "\$\(dirname "\$0"\)/lib\.sh"' outils/verifier.sh outils/ajouter.sh | wc -l
    expect:
      equals: "2"
  - name: "verifier.sh marche lancé depuis un autre dossier"
    run: |-
      cd / && "$HOME/memo-bash/outils/verifier.sh" > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=0"
  - name: "En échec, verifier.sh journalise une [ERREUR] horodatée, et garde le code 1"
    run: |-
      sortie=$(MEMO_URL=http://127.0.0.1:9 ./outils/verifier.sh 2>&1); code=$?; echo "$sortie" | grep -cE '^[0-9-]{10}T[0-9:]{8} \[ERREUR\] '; echo "code=$code"
    expect:
      matches: '^1\ncode=1$'
  - name: "ajouter.sh marche toujours, depuis un autre dossier"
    run: |-
      texte="Depuis la racine $(date +%s)"; cd / && "$HOME/memo-bash/outils/ajouter.sh" "$texte" > /dev/null 2>&1; curl -s http://127.0.0.1:8097/notes | python3 -c "import json, sys; print('présente' if sys.argv[1] in [n['texte'] for n in json.load(sys.stdin)] else 'absente')" "$texte"
    expect:
      equals: "présente"
  - name: "ShellCheck n'a rien à signaler (bibliothèque comprise)"
    run: |-
      shellcheck -x outils/lib.sh outils/verifier.sh outils/ajouter.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "source \"$(dirname \"$0\")/lib.sh\" : le dossier du script, pas le dossier courant."
  - "ShellCheck ne suit pas un source calculé : ajoute la ligne « # shellcheck source=outils/lib.sh » juste au-dessus, et lance-le avec -x."
  - "L'adresse vient maintenant de memo_url : url=$(memo_url)"
---

Fais passer `verifier.sh` et `ajouter.sh` à la bibliothèque :

- ils la chargent **depuis leur propre dossier** : `source "$(dirname "$0")/lib.sh"` ;
- l'adresse de Mémo vient de `memo_url` ;
- leurs erreurs passent par `mourir` (ou `journal ERREUR`), leurs messages par `journal INFO` ;
- ils gardent **exactement** le même comportement : mêmes codes de sortie (0, 1, 2), même mode d'emploi.

```bash
cd ~/memo-bash
./outils/verifier.sh; echo "code : $?"
MEMO_URL=http://127.0.0.1:9 ./outils/verifier.sh; echo "code : $?"
cd / && ~/memo-bash/outils/verifier.sh; cd ~/memo-bash
shellcheck -x outils/*.sh
```

Changer le code sans changer le comportement, c'est un **remaniement** (*refactoring*) : les vérifications des chapitres précédents doivent toujours passer.
