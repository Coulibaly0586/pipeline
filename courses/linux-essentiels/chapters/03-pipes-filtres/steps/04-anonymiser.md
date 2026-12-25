---
title: Anonymiser le journal avant de le partager
points: 20
checks:
  - name: "La copie anonymisée garde les 2000 lignes"
    run: |-
      wc -l < rapports/access-anonyme.log
    expect:
      equals: "2000"
  - name: "Plus aucune adresse IP complète n'y apparaît"
    run: |-
      grep -cE '^[0-9]+\.[0-9]+\.[0-9]+\.[1-9][0-9]* ' rapports/access-anonyme.log
    expect:
      equals: "0"
  - name: "Le dernier octet est remplacé par 0"
    run: |-
      head -3 rapports/access-anonyme.log | cut -d' ' -f1 | sort -u | paste -sd' '
    expect:
      contains: "198.51.100.0"
hints:
  - "sed -E active les expressions régulières étendues ; \\1 reprend le 1er groupe entre parenthèses."
  - "Le journal d'origine ne doit pas changer : écris le résultat dans un nouveau fichier."
---

Une adresse IP est une **donnée personnelle** (RGPD). Avant d'envoyer un journal à un collègue ou à un éditeur, on la tronque :

```bash
cd ~/serveur
sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+)\.[0-9]+/\1.0/' logs/access.log > rapports/access-anonyme.log
head -3 rapports/access-anonyme.log
diff <(head -3 logs/access.log) <(head -3 rapports/access-anonyme.log)
```

`<(commande)` présente la sortie d'une commande comme un fichier : pratique avec `diff`.
