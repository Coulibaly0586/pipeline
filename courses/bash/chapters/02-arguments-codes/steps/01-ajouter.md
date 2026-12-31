---
title: Ajouter une note depuis le terminal
points: 40
checks:
  - name: "Sans argument : un mode d'emploi, et le code 2"
    run: |-
      ./outils/ajouter.sh > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=2"
  - name: "Le mode d'emploi part sur la sortie d'erreur (et rien sur la sortie standard)"
    run: |-
      sortie=$(./outils/ajouter.sh 2> /dev/null); erreur=$(./outils/ajouter.sh 2>&1 > /dev/null); [ -z "$sortie" ] && grep -qi usage <<< "$erreur" && echo ok
    expect:
      equals: "ok"
  - name: "Avec un texte entre guillemets : la note arrive dans Mémo, en entier"
    run: |-
      texte="Vérification du $(date +%s) avec des espaces"; ./outils/ajouter.sh "$texte" > /dev/null && curl -s http://127.0.0.1:8097/notes | python3 -c "import json, sys; print('présente' if sys.argv[1] in [n['texte'] for n in json.load(sys.stdin)] else 'absente')" "$texte"
    expect:
      equals: "présente"
  - name: "ShellCheck n'a rien à signaler"
    run: |-
      shellcheck -x outils/ajouter.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "Le corps à envoyer : printf '{\"texte\": \"%s\"}' \"$1\" (un texte sans guillemets doubles suffit ici)."
  - "curl -X POST -d \"$corps\" envoie le corps ; -s -o /dev/null le rend silencieux."
---

Écris `outils/ajouter.sh`, qui ajoute une note à Mémo :

- il attend **exactement un** argument, le texte de la note ;
- sinon, il affiche un mode d'emploi **sur la sortie d'erreur** et s'arrête avec le code **2** ;
- il envoie la note à Mémo (`POST /notes`, corps `{"texte": "…"}`) et affiche « note ajoutée ».

```bash
cd ~/memo-bash
chmod +x outils/ajouter.sh
./outils/ajouter.sh; echo "code : $?"
./outils/ajouter.sh "Penser à arroser les plantes"
./outils/infos.sh
```

Essaie aussi `./outils/ajouter.sh Penser à arroser` sans guillemets : combien d'arguments ton script reçoit-il ?
