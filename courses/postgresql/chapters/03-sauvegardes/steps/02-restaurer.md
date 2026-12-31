---
title: Le test de restauration
points: 40
checks:
  - name: "restaurer-test.sh restaure la dernière sauvegarde dans memo_restauree, et compare"
    run: |-
      ./sauvegarder.sh > /dev/null 2>&1 && ./restaurer-test.sh 2>&1 | tail -n 1
    expect:
      matches: '^restauration vérifiée : [0-9]+ notes \(production : [0-9]+\)$'
  - name: "Le nombre de notes restauré est celui de la production"
    run: |-
      echo "$(docker compose exec -T db psql -U admin -d memo_restauree -tAc 'SELECT count(*) FROM notes') $(docker compose exec -T db psql -U admin -d memo -tAc 'SELECT count(*) FROM notes')" | awk '{print ($1 == $2) ? "identique" : $1 " contre " $2}'
    expect:
      equals: "identique"
  - name: "Les droits sont restaurés aussi : memo_app peut écrire dans memo_restauree"
    run: |-
      docker compose exec -T db psql -U admin -d memo_restauree -tAc "SELECT has_table_privilege('memo_app', 'notes', 'INSERT')"
    expect:
      equals: "t"
  - name: "Une restauration fausse est détectée : le script échoue si les nombres diffèrent"
    run: |-
      grep -cE 'exit 1|mourir|return 1' restaurer-test.sh
    expect:
      gt: 0
hints:
  - "dropdb --if-exists, puis createdb : le test repart toujours d'une base vide."
  - "Compare les deux count(*) : s'ils diffèrent, un message sur la sortie d'erreur et exit 1."
---

Écris `~/memo-pg/restaurer-test.sh`, le test de restauration de l'équipe :

1. il prend la **dernière** sauvegarde de `sauvegardes/` ;
2. il la restaure dans une base **à part**, `memo_restauree`, recréée vide à chaque fois ;
3. il compare le nombre de notes avec la production ;
4. il affiche, en dernière ligne, `restauration vérifiée : N notes (production : N)`, ou échoue (code 1) si les nombres diffèrent.

```bash
cd ~/memo-pg
chmod +x restaurer-test.sh
./sauvegarder.sh && ./restaurer-test.sh; echo "code : $?"
```

En production, ce test tourne chaque nuit, juste après la sauvegarde : le jour où il échoue, on le sait **avant** d'avoir besoin de la sauvegarde.
