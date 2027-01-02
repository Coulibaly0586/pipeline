---
title: L'ordonnance modifiée
points: 25
checks:
  - name: "integrite/rapport.txt nomme le fichier modifié"
    run: |-
      tar -xOzf sauvegardes/ordonnances-2026-09-13.tar.gz ordonnances/ord-007.txt > /dev/null && grep -ciE 'ord-007\.txt' integrite/rapport.txt
    expect:
      gt: 0
  - name: "Les douze ordonnances sont de nouveau conformes à leurs empreintes"
    run: |-
      (cd ordonnances && sha256sum -c SHA256SUMS 2> /dev/null | grep -cE ': (OK|Réussi)$')
    expect:
      equals: "12"
  - name: "Les empreintes de référence n'ont pas été refaites : elles correspondent à la sauvegarde"
    run: |-
      python3 - <<'PY'
      import hashlib, tarfile
      reference = {l.split()[1]: l.split()[0] for l in open("ordonnances/SHA256SUMS")}
      with tarfile.open("sauvegardes/ordonnances-2026-09-13.tar.gz") as a:
          print(all(hashlib.sha256(a.extractfile(m).read()).hexdigest() == reference.get(m.name.split("/")[1]) for m in a))
      PY
    expect:
      equals: "True"
hints:
  - "sha256sum -c se lance dans le dossier ordonnances, là où sont les fichiers."
  - "Ne recalcule pas SHA256SUMS : tu rendrais « conforme » le fichier falsifié. La référence vient d'avant l'incident."
  - "Extraire un seul fichier : tar -xzf sauvegardes/ordonnances-2026-09-13.tar.gz ordonnances/NOM"
---

Un voleur de données peut aussi en **modifier**. La clinique calcule chaque soir l'empreinte de ses ordonnances. Compare :

```bash
cd ~/cyber-akwaba/ordonnances
sha256sum -c SHA256SUMS
```

Un fichier ne correspond plus. Que dit la sauvegarde de la veille ?

```bash
cd ~/cyber-akwaba && mkdir -p integrite
tar -tzf sauvegardes/ordonnances-2026-09-13.tar.gz                 # ce qu'elle contient, sans rien extraire
```

**À toi** :

1. compare le fichier actuel et celui de la sauvegarde (`tar -xOzf …` affiche un fichier sans l'écrire, `diff` montre les différences) ;
2. écris dans `integrite/rapport.txt` le nom du fichier, la valeur d'avant et la valeur falsifiée ;
3. remets la bonne version, et vérifie de nouveau les douze empreintes.

Une dose multipliée par dix. Aucune alarme ne s'est déclenchée, le fichier s'ouvre normalement : sans empreinte, **personne ne l'aurait vu**.

> Et si l'attaquant avait aussi refait le fichier d'empreintes ? C'est pour cela qu'on garde la référence ailleurs, ou qu'on la **signe**. Ce sera l'objet du cours de cryptographie.
