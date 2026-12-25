---
title: Isoler les erreurs
points: 20
checks:
  - name: "rapports/erreurs-5xx.log contient les 35 erreurs serveur"
    run: |-
      wc -l < rapports/erreurs-5xx.log
    expect:
      equals: "35"
  - name: "Et uniquement des erreurs 5xx"
    run: |-
      grep -cvE '" 5[0-9]{2} ' rapports/erreurs-5xx.log
    expect:
      equals: "0"
  - name: "rapports/nb-404.txt contient le nombre de pages introuvables"
    run: |-
      tr -d ' \n' < rapports/nb-404.txt
    expect:
      equals: "117"
hints:
  - "Le statut est la 9e colonne : awk '$9 >= 500' fonctionne aussi."
  - "grep -c compte les lignes au lieu de les afficher."
---

Les erreurs **5xx** viennent du serveur (bug, panne) ; les **404**, de liens cassés ou de robots qui tâtonnent.

```bash
cd ~/serveur
grep -E '" 5[0-9]{2} ' logs/access.log > rapports/erreurs-5xx.log
wc -l rapports/erreurs-5xx.log

awk '$9 == 404' logs/access.log | wc -l > rapports/nb-404.txt
cat rapports/nb-404.txt

# Bonus : quelles pages renvoient des 404 ?
awk '$9 == 404 {print $7}' logs/access.log | sort | uniq -c | sort -rn
```
