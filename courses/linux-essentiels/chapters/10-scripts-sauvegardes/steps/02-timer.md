---
title: Planifier la sauvegarde avec un timer systemd
points: 30
checks:
  - name: "Le timer est actif et démarre au boot"
    run: |-
      systemctl is-active memo-sauvegarde.timer && systemctl is-enabled memo-sauvegarde.timer
    expect:
      equals: "active\nenabled"
  - name: "Il se déclenche chaque nuit à 3 h, avec rattrapage si la machine était éteinte"
    run: |-
      systemctl show memo-sauvegarde.timer -p TimersCalendar -p Persistent | sort | paste -sd' '
    expect:
      matches: "Persistent=yes TimersCalendar=.*OnCalendar=\\*-\\*-\\* 03:00:00"
  - name: "La dernière sauvegarde lancée par systemd a réussi"
    run: |-
      systemctl show memo-sauvegarde.service -p Result -p ExecMainStatus | sort | paste -sd' '
    expect:
      equals: "ExecMainStatus=0 Result=success"
  - name: "Au moins une archive existe"
    run: |-
      find /srv/memo/sauvegardes -name 'memo-*.tar.gz' | wc -l
    expect:
      gt: 0
hints:
  - "Le service tourne sous memo : il peut lire /srv/memo/data, et écrire dans /srv/memo/sauvegardes qui lui appartient."
  - "systemctl list-timers montre la prochaine exécution ; journalctl -u memo-sauvegarde le résultat."
---

Le dossier des sauvegardes appartient à `memo` (lecture pour tous, pour pouvoir vérifier qu'elles existent) :

```bash
sudo install -d -o memo -g memo -m 755 /srv/memo/sauvegardes
```

Le **service** : `/etc/systemd/system/memo-sauvegarde.service`

```ini
[Unit]
Description=Sauvegarde des données de Mémo

[Service]
Type=oneshot
User=memo
Group=memo
ExecStart=/usr/local/bin/memo-sauvegarde
```

Le **timer** : `/etc/systemd/system/memo-sauvegarde.timer`

```ini
[Unit]
Description=Sauvegarde quotidienne de Mémo

[Timer]
OnCalendar=*-*-* 03:00:00
Persistent=true
RandomizedDelaySec=15min

[Install]
WantedBy=timers.target
```

```bash
sudo nano /etc/systemd/system/memo-sauvegarde.service
sudo nano /etc/systemd/system/memo-sauvegarde.timer
sudo systemctl daemon-reload
sudo systemctl enable --now memo-sauvegarde.timer
systemctl list-timers memo-sauvegarde.timer
sudo systemctl start memo-sauvegarde.service        # une première sauvegarde, tout de suite
journalctl -u memo-sauvegarde --no-pager -n 5
ls -l /srv/memo/sauvegardes
```
