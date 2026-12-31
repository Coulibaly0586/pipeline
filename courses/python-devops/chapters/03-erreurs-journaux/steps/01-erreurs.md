---
title: Des erreurs en une ligne
points: 40
checks:
  - name: "Mémo injoignable : code 1, et pas de trace Python"
    run: |-
      erreur=$(.venv/bin/python memoctl.py --url http://127.0.0.1:9 etat 2>&1 > /dev/null); code=$?; echo "code=$code trace=$(grep -c Traceback <<< "$erreur")"
    expect:
      equals: "code=1 trace=0"
  - name: "Un message ERROR qui donne l'adresse, sur la sortie d'erreur (rien sur la sortie standard)"
    run: |-
      sortie=$(.venv/bin/python memoctl.py --url http://127.0.0.1:9 etat 2> /dev/null); erreur=$(.venv/bin/python memoctl.py --url http://127.0.0.1:9 etat 2>&1 > /dev/null); [ -z "$sortie" ] && grep -E '^ERROR .*127\.0\.0\.1:9' <<< "$erreur" > /dev/null && echo ok
    expect:
      equals: "ok"
  - name: "Une erreur HTTP (404) aussi : code 1, et le code HTTP dans le message"
    run: |-
      erreur=$(.venv/bin/python memoctl.py --url http://127.0.0.1:8098/nulle-part etat 2>&1 > /dev/null); code=$?; echo "code=$code"; grep -c 404 <<< "$erreur"
    expect:
      matches: '^code=1\n[1-9]'
  - name: "-v affiche les requêtes envoyées (niveau DEBUG)"
    run: |-
      .venv/bin/python memoctl.py -v etat 2>&1 > /dev/null | grep -cE '^DEBUG .*GET .*/sante'
    expect:
      gt: 0
  - name: "Sans -v, aucune ligne DEBUG"
    run: |-
      .venv/bin/python memoctl.py etat 2>&1 > /dev/null | grep -c '^DEBUG'
    expect:
      equals: "0"
hints:
  - "Un seul try/except, dans main(), autour de l'appel de la sous-commande : except requests.RequestException as erreur."
  - "logging.basicConfig(format=\"%(levelname)s %(message)s\") : le niveau en premier mot."
  - "-v se déclare sur le parseur principal : parseur.add_argument(\"-v\", \"--verbeux\", action=\"store_true\")."
---

Rends memoctl présentable quand ça va mal :

- les erreurs de requests sont attrapées **dans `main()`** : un message `ERROR …` en une ligne, qui donne l'adresse de Mémo, et le code **1** ;
- les messages passent par `logging`, au format `NIVEAU message`, sur la sortie d'erreur ;
- l'option globale `-v` (`--verbeux`) affiche aussi les lignes `DEBUG`, dont chaque requête envoyée (`GET <url>`).

```bash
cd ~/memo-py
.venv/bin/python memoctl.py --url http://127.0.0.1:9 etat; echo "code : $?"
.venv/bin/python memoctl.py --url http://127.0.0.1:8098/nulle-part etat; echo "code : $?"
.venv/bin/python memoctl.py -v lister --limite 1
```
