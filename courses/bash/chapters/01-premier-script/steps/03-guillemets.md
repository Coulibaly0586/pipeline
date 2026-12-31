---
title: Le piège des espaces
points: 25
checks:
  - name: "outils/archiver.sh copie les notes dans « archives du jour »"
    run: |-
      ./outils/archiver.sh > /dev/null && ls "archives du jour"/notes-*.json | wc -l
    expect:
      gt: 0
  - name: "Aucun dossier parasite (archives, du, jour) : les guillemets sont là"
    run: |-
      [ ! -e archives ] && [ ! -e du ] && [ ! -e jour ] && echo propre || echo "dossiers parasites : $(ls -d archives du jour 2> /dev/null | tr '\n' ' ')"
    expect:
      equals: "propre"
  - name: "ShellCheck n'a rien à signaler"
    run: |-
      shellcheck -x outils/archiver.sh && echo propre
    expect:
      equals: "propre"
hints:
  - "Des dossiers archives, du et jour sont apparus ? Supprime-les (rmdir), ajoute les guillemets, relance."
  - "date +%F donne la date du jour au format 2026-12-31."
---

Écris `outils/archiver.sh`, qui copie le fichier des notes (`data/notes.json`) dans un dossier dont le nom contient des espaces :

- le dossier de destination est dans une variable : `destination="archives du jour"` ;
- il est créé s'il n'existe pas (`mkdir -p`) ;
- la copie s'appelle `notes-<date du jour>.json` ;
- le script affiche le chemin de la copie.

```bash
cd ~/memo-bash
chmod +x outils/archiver.sh
./outils/archiver.sh
ls -la
```

Fais l'expérience : retire les guillemets autour de `"$destination"`, relance, regarde les dossiers créés, puis demande à `shellcheck` ce qu'il en pense. Remets les guillemets et supprime les dossiers parasites avant de vérifier.
