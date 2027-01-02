---
title: Exploiter sudo, puis le réparer
points: 40
checks:
  - name: "Le travail est toujours possible : redémarrer, et lire le journal"
    run: |-
      docker exec -u exploitation identites-bastion sh -c 'sudo -n /usr/local/bin/redemarrer-rendezvous && sudo -n /bin/cat /var/log/akwaba/rendezvous.log' | wc -l | xargs
    expect:
      equals: "2"
  - name: "find ne donne plus root"
    run: |-
      docker exec -u exploitation identites-bastion sudo -n find /etc/shadow -exec id -un ';' 2> /dev/null || echo fermé
    expect:
      equals: "fermé"
  - name: "Le joker ne permet plus de remonter jusqu'à /etc/shadow"
    run: |-
      docker exec -u exploitation identites-bastion sudo -n /bin/cat /var/log/akwaba/../../../etc/shadow 2> /dev/null | wc -l | xargs
    expect:
      equals: "0"
  - name: "Aucun autre chemin : ni joker, ni ALL, ni argument libre"
    run: |-
      docker exec identites-bastion sudo -l -U exploitation | grep NOPASSWD | grep -cE '\*|: ALL|redemarrer-rendezvous$|find|sh$'
    expect:
      equals: "0"
  - name: "Le fichier installé sur le bastion est bien celui de ton dossier"
    run: |-
      docker exec identites-bastion cat /etc/sudoers.d/akwaba | cmp -s - bastion/etc/sudoers && echo identique
    expect:
      equals: "identique"
hints:
  - "Le bastion ne relit sudoers qu'au démarrage : docker compose restart bastion, puis docker logs identites-bastion."
  - "« sudoers refusé par visudo » : il y a une erreur de syntaxe, et aucun droit n'a été installé."
  - "Deux lignes suffisent. Un chemin complet, suivi des arguments exacts ; \"\" à la fin veut dire : aucun argument."
---

Le compte `exploitation` a trois droits `sudo`, qui ont l'air raisonnables :

```bash
cd ~/identites-akwaba
cat bastion/etc/sudoers
```

Essaie-les comme un attaquant qui aurait pris ce compte, sur **ton** bastion :

```bash
cd ~/identites-akwaba
docker exec -u exploitation identites-bastion sudo find /etc/shadow -exec id -un ';'
docker exec -u exploitation identites-bastion sudo cat /var/log/akwaba/../../../etc/shadow | head -n 2
```

Root, deux fois. Un outil de recherche et un simple `cat` ont suffi.

**À toi** : réécris `bastion/etc/sudoers`. L'équipe doit encore pouvoir redémarrer les rendez-vous et lire `/var/log/akwaba/rendezvous.log`. Rien d'autre.

```bash
cd ~/identites-akwaba
docker compose restart bastion && sleep 2 && docker logs identites-bastion 2>&1 | grep bastion | tail -n 1
docker exec -u exploitation identites-bastion sudo -n redemarrer-rendezvous
```
