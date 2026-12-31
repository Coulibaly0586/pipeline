---
title: Une sauvegarde qui ne laisse jamais de déchets
points: 45
checks:
  - name: "Le script est en mode strict (set -euo pipefail)"
    run: |-
      grep -cx 'set -euo pipefail' outils/sauvegarder.sh
    expect:
      equals: "1"
  - name: "Mémo répond : une nouvelle sauvegarde, du JSON valide, dans sauvegardes/"
    run: |-
      sleep 1; avant=$(ls sauvegardes/notes-*.json 2> /dev/null | wc -l); ./outils/sauvegarder.sh > /dev/null 2>&1; apres=$(ls sauvegardes/notes-*.json 2> /dev/null | wc -l); dernier=$(ls -t sauvegardes/notes-*.json | head -n 1); python3 -m json.tool "$dernier" > /dev/null && [ "$apres" -gt "$avant" ] && echo "sauvegarde valide"
    expect:
      equals: "sauvegarde valide"
  - name: "Mémo injoignable : un échec, aucune sauvegarde à moitié faite, aucun fichier temporaire oublié"
    run: |-
      t=$(mktemp -d); avant=$(ls sauvegardes 2> /dev/null | wc -l); MEMO_URL=http://127.0.0.1:9 TMPDIR="$t" ./outils/sauvegarder.sh > /dev/null 2>&1; code=$?; apres=$(ls sauvegardes 2> /dev/null | wc -l); reste=$(ls -A "$t" | wc -l); rm -rf "$t"; echo "code=$code nouveaux=$((apres - avant)) temporaires=$reste"
    expect:
      matches: '^code=[1-9][0-9]* nouveaux=0 temporaires=0$'
  - name: "ShellCheck n'a rien à signaler"
    run: |-
      shellcheck -x outils/sauvegarder.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "tmp=$(mktemp -d) puis trap 'rm -rf \"$tmp\"' EXIT, juste après : le nettoyage est garanti."
  - "Avec set -e, un curl -sf qui échoue arrête le script : le mv n'a jamais lieu."
  - "Le nom : sauvegardes/notes-$(date +%Y%m%d-%H%M%S).json"
---

Écris `outils/sauvegarder.sh`, la sauvegarde des notes de Mémo :

1. mode strict, et la bibliothèque commune ;
2. un dossier temporaire avec `mktemp -d`, **supprimé à la sortie quoi qu'il arrive** (`trap`) ;
3. les notes téléchargées (`GET /notes`) dans le dossier temporaire, puis **vérifiées** (c'est du JSON valide) ;
4. seulement alors, déplacées dans `sauvegardes/notes-<date>-<heure>.json` ;
5. un journal `INFO` avec le chemin de la sauvegarde.

```bash
cd ~/memo-bash
chmod +x outils/sauvegarder.sh
./outils/sauvegarder.sh && ls -l sauvegardes/
MEMO_URL=http://127.0.0.1:9 ./outils/sauvegarder.sh; echo "code : $?"
ls sauvegardes/ /tmp | head
```

Fais l'essai sans le `trap` : lance la version injoignable, puis regarde ce qui traîne dans `/tmp`.
