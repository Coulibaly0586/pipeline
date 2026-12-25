---
title: "Qui frappe le plus fort ? Le top 5 des clients"
points: 25
checks:
  - name: "rapports/top-ip.txt contient exactement 5 lignes"
    run: |-
      wc -l < rapports/top-ip.txt
    expect:
      equals: "5"
  - name: "Le client le plus actif est en tête, avec son nombre de requêtes"
    run: |-
      head -1 rapports/top-ip.txt
    expect:
      matches: '^ *666 198\.51\.100\.7$'
hints:
  - "La 1re colonne ($1) d'une ligne du journal est l'adresse du client."
  - "sort | uniq -c | sort -rn : trier, compter, puis trier par nombre décroissant."
---

Question d'exploitation classique : **un client surcharge-t-il le serveur ?** Construis le pipeline pas à pas, en ajoutant un maillon à la fois :

```bash
cd ~/serveur
awk '{print $1}' logs/access.log | head
awk '{print $1}' logs/access.log | sort | uniq -c | head
awk '{print $1}' logs/access.log | sort | uniq -c | sort -rn | head -5
awk '{print $1}' logs/access.log | sort | uniq -c | sort -rn | head -5 > rapports/top-ip.txt
cat rapports/top-ip.txt
```

Un seul client fait un tiers des requêtes : c'est le genre de chose qu'on limite ensuite avec nginx (`limit_req`) ou le pare-feu.
