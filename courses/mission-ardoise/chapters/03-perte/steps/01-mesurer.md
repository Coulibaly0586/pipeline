---
title: Mesurer la perte
points: 50
checks:
  - name: "perte.md donne la dernière note récupérée"
    run: |-
      m=$(docker compose exec -T db psql -U postgres -d ardoise -tAc "SELECT to_char(max(cree_le) AT TIME ZONE 'UTC', 'HH24 MI') FROM notes"); grep -cE "${m% *}[:h ]+${m#* }" livrables/perte.md
    expect:
      gt: 0
  - name: "… et le RPO réel, environ 4 h 30"
    run: |-
      grep -iE 'RPO' livrables/perte.md | grep -cE '(0?4|270) ?(h|:|heures?|min)'
    expect:
      gt: 0
  - name: "… et pourquoi la reprise s'arrête là : le segment manquant"
    run: |-
      s=$(cd hors-site && sha256sum -c SHA256SUMS 2> /dev/null | grep -v ': OK$' | grep -oE '[0-9A-F]{24}' | head -n 1); grep -c "${s:-introuvable}" livrables/perte.md
    expect:
      gt: 0
hints:
  - "La dernière écriture avant l'incendie est dans journal-hebergeur.txt (la ligne « app »)."
  - "PostgreSQL calcule l'écart pour toi : SELECT timestamptz '… UTC' - max(cree_le) FROM notes;"
---

Karim te demande : « on a perdu quoi, exactement ? » Réponds avec des heures, et des preuves.

```bash
cd ~/ardoise
grep -E ' app | datacenter ' journal-hebergeur.txt
docker compose exec -T db psql -U postgres -d ardoise -c "SELECT max(cree_le) AS derniere_recuperee FROM notes"
docker compose logs db | grep -E 'restored log file|redo done|new timeline'
```

Calcule l'écart entre la dernière écriture avant l'incendie (journal de l'hébergeur) et la dernière note récupérée, avec PostgreSQL :

```bash
derniere=$(grep ' app ' journal-hebergeur.txt | cut -c1-23)
docker compose exec -T db psql -U postgres -d ardoise -c "SELECT timestamptz '$derniere' - max(cree_le) AS rpo FROM notes"
```

Écris `livrables/perte.md` :

- la dernière écriture avant l'incendie, et la dernière note récupérée (avec l'heure) ;
- le **RPO réel** (une ligne qui commence par « RPO ») ;
- pourquoi la reprise s'est arrêtée là : le dernier segment rejoué, celui qui manque, et ce que dit le journal de l'hébergeur ;
- ce qu'il aurait fallu pour perdre moins (une phrase : on y reviendra au post-mortem).
