---
title: Le script de sauvegarde
points: 40
checks:
  - name: "sauvegarder.sh crée une sauvegarde de la base et une des rôles"
    run: |-
      a=$(ls sauvegardes/memo-*.dump 2> /dev/null | wc -l); b=$(ls sauvegardes/globals-*.sql 2> /dev/null | wc -l); sleep 1; ./sauvegarder.sh > /dev/null 2>&1; echo "$(( $(ls sauvegardes/memo-*.dump | wc -l) - a )) $(( $(ls sauvegardes/globals-*.sql | wc -l) - b ))"
    expect:
      equals: "1 1"
  - name: "La dernière sauvegarde est lisible par pg_restore, avec les données des notes"
    run: |-
      f=$(ls -t sauvegardes/memo-*.dump | head -n 1); docker compose exec -T db pg_restore -l < "$f" | grep -c 'TABLE DATA public notes'
    expect:
      equals: "1"
  - name: "La sauvegarde des rôles contient memo_app et memo_lecture"
    run: |-
      f=$(ls -t sauvegardes/globals-*.sql | head -n 1); grep -cE 'CREATE ROLE (memo_app|memo_lecture);' "$f"
    expect:
      equals: "2"
  - name: "Le script s'arrête à la première erreur (set -euo pipefail)"
    run: |-
      grep -cx 'set -euo pipefail' sauvegarder.sh
    expect:
      equals: "1"
hints:
  - "docker compose exec -T : sans -T, Docker ajoute des retours chariot dans la sortie, et le dump est abîmé."
  - "Le nom : sauvegardes/memo-$(date +%Y%m%d-%H%M%S).dump"
---

Écris `~/memo-pg/sauvegarder.sh`, qui fait les deux sauvegardes de la théorie dans `sauvegardes/` :

- la base `memo`, avec `pg_dump -Fc` : `sauvegardes/memo-<date>-<heure>.dump` ;
- les rôles, avec `pg_dumpall --globals-only` : `sauvegardes/globals-<date>-<heure>.sql` ;
- en mode strict, et en affichant les deux chemins.

```bash
cd ~/memo-pg
chmod +x sauvegarder.sh
./sauvegarder.sh
ls -lh sauvegardes/
docker compose exec -T db pg_restore -l < "$(ls -t sauvegardes/memo-*.dump | head -n 1)" | head -20
```
