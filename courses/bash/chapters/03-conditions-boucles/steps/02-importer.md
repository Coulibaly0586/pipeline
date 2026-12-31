---
title: Importer des notes depuis un fichier
points: 40
checks:
  - name: "Les lignes vides et les commentaires (#) sont ignorés : 3 notes importées"
    run: |-
      f=$(mktemp); printf 'Import un\n\n# un commentaire\nImport deux, avec  des espaces \nImport trois\n' > "$f"; ./outils/importer.sh "$f" 2>&1 | tail -n 1; rm -f "$f"
    expect:
      equals: "3 notes importées"
  - name: "Chaque note arrive intacte, espaces compris"
    run: |-
      curl -s http://127.0.0.1:8097/notes | python3 -c "import json, sys; t = [n['texte'] for n in json.load(sys.stdin)]; print('intacte' if 'Import deux, avec  des espaces ' in t else 'abîmée ou absente')"
    expect:
      equals: "intacte"
  - name: "Un fichier qui n'existe pas : un message et le code 1"
    run: |-
      ./outils/importer.sh /nulle/part.txt > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=1"
  - name: "ShellCheck n'a rien à signaler"
    run: |-
      shellcheck -x outils/importer.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "while IFS= read -r ligne; do … done < \"$fichier\" : IFS= garde les espaces, -r garde les \\."
  - "Un compteur : compte=$((compte + 1)). Il survit à la boucle parce qu'elle lit avec <, sans pipe."
  - "Pour réutiliser ton script d'ajout : ./outils/ajouter.sh \"$ligne\" > /dev/null"
---

Écris `outils/importer.sh <fichier>`, qui importe un fichier de notes, **une note par ligne** :

- les lignes vides et les lignes qui commencent par `#` sont ignorées ;
- chaque note est gardée **intacte**, espaces compris ;
- à la fin, il affiche `N notes importées` (dernière ligne) ;
- un fichier introuvable : un message sur la sortie d'erreur, et le code **1**.

```bash
cd ~/memo-bash
cat > a-importer.txt <<'EOF'
# Les notes de la réunion d'équipe
Mettre à jour la documentation

Planifier la migration du serveur
EOF
chmod +x outils/importer.sh
./outils/importer.sh a-importer.txt
./outils/infos.sh
```

Compare avec `for ligne in $(cat a-importer.txt)` : combien de « notes » obtiendrais-tu ?
