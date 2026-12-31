---
title: La bibliothèque commune
points: 40
checks:
  - name: "journal INFO … : horodatage, niveau entre crochets, message"
    run: |-
      bash -c 'source outils/lib.sh; journal INFO "bonjour le monde"' 2>&1
    expect:
      matches: '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2} \[INFO\] bonjour le monde$'
  - name: "Le journal part sur la sortie d'erreur (rien sur la sortie standard)"
    run: |-
      bash -c 'source outils/lib.sh; journal INFO "test"' 2> /dev/null | wc -c
    expect:
      equals: "0"
  - name: "mourir écrit une ERREUR et arrête le script avec le code 1"
    run: |-
      bash -c 'source outils/lib.sh; mourir "plus rien ne va"; echo "jamais affiché"' 2>&1; echo "code=$?"
    expect:
      matches: '\[ERREUR\] plus rien ne va\ncode=1$'
  - name: "memo_url : MEMO_URL, ou http://127.0.0.1:8097 par défaut"
    run: |-
      echo "$(bash -c 'source outils/lib.sh; memo_url') $(MEMO_URL=http://ailleurs:1 bash -c 'source outils/lib.sh; memo_url')"
    expect:
      equals: "http://127.0.0.1:8097 http://ailleurs:1"
  - name: "Charger la bibliothèque n'affiche rien et ne fait rien"
    run: |-
      bash -c 'source outils/lib.sh' 2>&1 | wc -c
    expect:
      equals: "0"
hints:
  - "L'horodatage : date +%Y-%m-%dT%H:%M:%S"
  - "journal NIVEAU message… : le niveau est $1, le message est le reste (shift, puis \"$*\")."
  - "Pas de #!/usr/bin/env bash obligatoire dans une bibliothèque, mais un commentaire « # shellcheck shell=bash » aide ShellCheck."
---

Écris `outils/lib.sh`, la bibliothèque commune de memo-ops. Elle **définit** trois fonctions, et ne fait rien d'autre :

| Fonction | Rôle |
|---|---|
| `journal NIVEAU message…` | écrit `<date>T<heure> [NIVEAU] message` sur la sortie d'erreur |
| `mourir message…` | journalise le message en `ERREUR`, puis arrête le script avec le code 1 |
| `memo_url` | affiche `$MEMO_URL`, ou `http://127.0.0.1:8097` par défaut |

Essaie-la depuis le terminal :

```bash
cd ~/memo-bash
source outils/lib.sh
journal INFO "la bibliothèque est chargée"
memo_url
( mourir "essai" ); echo "code : $?"
```

(Les parenthèses lancent `mourir` dans un sous-shell : sans elles, c'est ton terminal qui se fermerait.)
