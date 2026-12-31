---
title: Ce qui est vraiment utilisable
points: 60
checks:
  - name: "Le bucket est intact : seul le fichier perdu pendant le transfert manque"
    run: |-
      cd hors-site && sha256sum -c SHA256SUMS 2> /dev/null | grep -vc ': OK$'
    expect:
      equals: "1"
  - name: "L'inventaire déclare le dump de la dernière nuit inutilisable"
    run: |-
      d=$(ls hors-site/quotidien/ardoise-*.dump | sort | tail -n 1 | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}'); grep -E "$d" livrables/inventaire.md | grep -ciE 'inutilisable|tronqu|corrompu|illisible|incomplet'
    expect:
      gt: 0
  - name: "Il nomme le segment de WAL qui manque"
    run: |-
      s=$(cd hors-site && sha256sum -c SHA256SUMS 2> /dev/null | grep -v ': OK$' | grep -oE '[0-9A-F]{24}' | head -n 1); grep -c "${s:-introuvable}" livrables/inventaire.md
    expect:
      gt: 0
  - name: "Il donne la vraie version de PostgreSQL des sauvegardes"
    run: |-
      v=$(tar -xzOf hors-site/base/base.tar.gz PG_VERSION); grep -ciE "postgre(sql|s)?[ :-]*$v" livrables/inventaire.md
    expect:
      gt: 0
hints:
  - "sha256sum -c se lance depuis hors-site/ : les chemins de SHA256SUMS sont relatifs (./wal/…)."
  - "pg_restore --list ne lit que la table des matières, au début du fichier. Relis tout : pg_restore -f /dev/null."
  - "La version d'une sauvegarde physique : tar -xzOf hors-site/base/base.tar.gz PG_VERSION. Le LISEZMOI date de 2023."
---

Vérifie chaque sauvegarde, de la plus simple vérification à la plus sûre. D'abord, les sommes de contrôle, calculées sur l'ancien serveur avant l'envoi :

```bash
cd ~/ardoise/hors-site
sha256sum -c SHA256SUMS
```

Puis la version de PostgreSQL de la sauvegarde physique, et une **relecture complète** de chaque dump avec cette version (le bucket est monté en lecture seule) :

```bash
cd ~/ardoise
tar -xzOf hors-site/base/base.tar.gz PG_VERSION
for f in hors-site/quotidien/*.dump; do
  echo "== $f"
  docker run --rm -v "$PWD/hors-site:/hors-site:ro" postgres:17-alpine \
    pg_restore -f /dev/null "/hors-site/quotidien/$(basename "$f")" \
    && echo "relu en entier" || echo "ÉCHEC : ce dump ne se relit pas en entier"
done
```

Écris `livrables/inventaire.md` : une ligne par sauvegarde (les deux dumps, la sauvegarde de base, les archives WAL) avec ce que tu as vérifié et ton **verdict** (utilisable, inutilisable, incomplet…), le nom exact de ce qui manque, et la version de PostgreSQL à installer. Ajoute ce qui est faux dans le `LISEZMOI` de Julien.

Note tes constats dans la main courante au fur et à mesure.

> Ne corrige rien dans `hors-site/`, même le `LISEZMOI` : à la fin, `sha256sum -c` doit prouver que tu n'y as pas touché.
