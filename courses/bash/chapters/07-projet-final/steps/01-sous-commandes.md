---
title: Une commande, des sous-commandes
points: 40
checks:
  - name: "memo-ops aide : code 0, et chaque sous-commande est citée"
    run: |-
      sortie=$(./memo-ops aide 2>&1); code=$?; n=0; for c in sante ajouter importer sauvegarder exporter rapport; do grep -qw "$c" <<< "$sortie" && n=$((n + 1)); done; echo "code=$code citées=$n"
    expect:
      equals: "code=0 citées=6"
  - name: "Une sous-commande inconnue, ou aucune : l'aide sur la sortie d'erreur, code 2"
    run: |-
      ./memo-ops nimporte-quoi > /dev/null 2>&1; a=$?; ./memo-ops > /dev/null 2>&1; b=$?; c=$(./memo-ops nimporte-quoi 2> /dev/null | wc -c); echo "$a $b $c"
    expect:
      equals: "2 2 0"
  - name: "Les codes de sortie traversent memo-ops (sante : 0, puis 2)"
    run: |-
      ./memo-ops sante > /dev/null 2>&1; a=$?; ./memo-ops sante 0 0 > /dev/null 2>&1; b=$?; echo "$a $b"
    expect:
      equals: "0 2"
  - name: "Les arguments traversent intacts (ajouter avec des espaces)"
    run: |-
      texte="Par memo-ops,  deux espaces $(date +%s)"; ./memo-ops ajouter "$texte" > /dev/null 2>&1; curl -s http://127.0.0.1:8097/notes | jq -r --arg t "$texte" 'map(.texte) | index($t) != null'
    expect:
      equals: "true"
  - name: "memo-ops exporter : l'en-tête du CSV"
    run: |-
      ./memo-ops exporter 2> /dev/null | head -n 1
    expect:
      equals: "date,texte"
hints:
  - "shift retire la sous-commande : \"$@\" contient alors seulement ses arguments."
  - "exec \"$outils/sante.sh\" \"$@\" : le code de sortie est celui du script."
  - "Le dossier des outils, même via un lien : outils=\"$(dirname \"$(readlink -f \"$0\")\")/outils\""
---

Écris `~/memo-bash/memo-ops`, le point d'entrée unique, selon le cahier des charges de la théorie :

- une sous-commande par script de `outils/`, plus `aide` ;
- les arguments et les codes de sortie **traversent** intacts ;
- une sous-commande inconnue ou absente : l'aide sur la sortie d'erreur, code 2 ;
- mode strict, et ShellCheck sans rien à signaler.

```bash
cd ~/memo-bash
chmod +x memo-ops
./memo-ops aide
./memo-ops sante; echo "code : $?"
./memo-ops ajouter "Écrite par memo-ops"
./memo-ops exporter | tail -n 2
./memo-ops nimporte-quoi; echo "code : $?"
```
