---
title: Générer le journal d'accès à analyser
points: 15
checks:
  - name: "logs/access.log contient 2000 requêtes"
    run: |-
      wc -l < logs/access.log
    expect:
      equals: "2000"
  - name: "Au format des journaux nginx"
    run: |-
      head -1 logs/access.log
    expect:
      matches: '^[0-9.]+ - - \[[^]]+\] "GET /[a-z/]* HTTP/1\.1" [0-9]{3} [0-9]+ "-" "[^"]+"$'
hints:
  - "La commande awk est longue : copie-la d'un bloc, avec le bouton Copier."
---

Pour s'entraîner, il faut un journal réaliste. Cette commande `awk` en fabrique un de 2000 requêtes. Il est **identique chez tout le monde** : pas de hasard, seulement des calculs.

```bash
cd ~/serveur
awk 'BEGIN {
  split("/ /notes /sante /notes/1 /admin", pages, " ")
  for (i = 1; i <= 2000; i++) {
    ip = (i % 3 == 0) ? "198.51.100.7" : "203.0.113." (i * 7 % 23 + 1)
    statut = (i % 17 == 0) ? 404 : ((i % 53 == 0) ? 500 : 200)
    printf "%s - - [25/Dec/2026:%02d:%02d:%02d +0100] \"GET %s HTTP/1.1\" %d %d \"-\" \"curl/8.5\"\n",
      ip, 10 + int(i / 3600), int(i / 60) % 60, i % 60, pages[i % 5 + 1], statut, 200 + i % 700
  }
}' > logs/access.log
head -3 logs/access.log
wc -l logs/access.log
```
