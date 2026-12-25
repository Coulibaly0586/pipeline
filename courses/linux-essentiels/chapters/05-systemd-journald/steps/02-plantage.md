---
title: Simuler un plantage et lire le journal
points: 45
checks:
  - name: "systemd a relancé Mémo au moins une fois après un plantage"
    run: |-
      systemctl show memo -p NRestarts --value
    expect:
      gt: 0
  - name: "Mémo répond toujours"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/sante
    expect:
      equals: "200"
  - name: "rapports/journal-memo.txt contient le démarrage de Mémo, vu par journald"
    run: |-
      grep -q "memo: démarré sur 127.0.0.1:8080" rapports/journal-memo.txt
  - name: "La note ajoutée a survécu au plantage"
    run: |-
      curl -s http://127.0.0.1:8080/notes
    expect:
      contains: "Premier service systemd"
hints:
  - "SIGKILL (9) simule un vrai plantage : Mémo n'a pas le temps de s'arrêter proprement, systemd le relance."
  - "Sans le groupe adm, journalctl n'affiche rien : sudo journalctl -u memo … > rapports/journal-memo.txt fonctionne aussi."
---

Un plantage brutal, c'est un `kill -9` : le programme meurt sans prévenir.

```bash
systemctl show memo -p MainPID -p NRestarts
sudo kill -9 "$(systemctl show memo -p MainPID --value)"
sleep 3
systemctl show memo -p MainPID -p NRestarts     # nouveau PID, NRestarts=1
curl -s http://127.0.0.1:8080/sante; echo
```

Le journal raconte toute l'histoire :

```bash
journalctl -u memo -n 20 --no-pager
journalctl -u memo --no-pager | tee ~/serveur/rapports/journal-memo.txt | grep -E "démarré|Main process exited|Scheduled restart"
```

Avec `systemctl stop memo`, en revanche, NRestarts n'augmente pas : un arrêt **demandé** n'est pas une panne.
