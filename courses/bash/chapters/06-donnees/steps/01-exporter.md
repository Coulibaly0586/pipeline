---
title: Exporter les notes en CSV
points: 40
checks:
  - name: "ajouter.sh accepte maintenant les guillemets et les virgules (JSON fabriqué par jq)"
    run: |-
      texte="Il a dit \"bonjour\", puis \"au revoir\" $(date +%s)"; ./outils/ajouter.sh "$texte" > /dev/null 2>&1; curl -s http://127.0.0.1:8097/notes | jq -r --arg t "$texte" 'map(.texte) | index($t) != null'
    expect:
      equals: "true"
  - name: "La première ligne de l'export est l'en-tête date,texte"
    run: |-
      ./outils/exporter.sh 2> /dev/null | head -n 1
    expect:
      equals: "date,texte"
  - name: "Une ligne par note, ni plus ni moins"
    run: |-
      lignes=$(./outils/exporter.sh 2> /dev/null | wc -l); notes=$(curl -s http://127.0.0.1:8097/notes | jq length); [ "$lignes" -eq $((notes + 1)) ] && echo juste || echo "$lignes lignes pour $notes notes"
    expect:
      equals: "juste"
  - name: "Le CSV se relit sans erreur, guillemets et virgules compris"
    run: |-
      ./outils/exporter.sh 2> /dev/null | python3 -c "import csv, json, sys, urllib.request; lu = [r['texte'] for r in csv.DictReader(sys.stdin)]; vrai = [n['texte'] for n in json.load(urllib.request.urlopen('http://127.0.0.1:8097/notes'))]; print('fidèle' if lu == vrai else 'abîmé')"
    expect:
      equals: "fidèle"
hints:
  - "Pas de jq ? sudo apt install -y jq"
  - "L'en-tête d'abord (echo \"date,texte\"), puis jq -r '.[] | [.date, .texte] | @csv'."
  - "Dans ajouter.sh : corps=$(jq -n --arg texte \"$1\" '{texte: $texte}')"
---

Deux améliorations, grâce à `jq` :

1. **`ajouter.sh`** fabrique son JSON avec `jq -n --arg` : une note avec des guillemets ou des virgules doit passer intacte ;
2. **`outils/exporter.sh`** écrit sur la sortie standard un CSV de toutes les notes : l'en-tête `date,texte`, puis une ligne par note, échappée avec `@csv`.

```bash
cd ~/memo-bash
./outils/ajouter.sh 'Acheter du café, du thé et des "petits gâteaux"'
chmod +x outils/exporter.sh
./outils/exporter.sh
./outils/exporter.sh > export.csv && column -s, -t < export.csv | head
```

L'export sur la sortie standard, les messages sur la sortie d'erreur : `> export.csv` ne capture que les données.
