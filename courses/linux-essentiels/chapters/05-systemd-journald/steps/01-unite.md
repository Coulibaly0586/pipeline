---
title: Écrire l'unité de Mémo
points: 35
checks:
  - name: "Le service memo est actif"
    run: |-
      systemctl is-active memo
    expect:
      equals: "active"
  - name: "Il démarre au boot"
    run: |-
      systemctl is-enabled memo
    expect:
      equals: "enabled"
  - name: "Il tourne sous l'utilisateur memo (réponse de Mémo lui-même)"
    run: |-
      curl -s http://127.0.0.1:8080/sante
    expect:
      contains: '"utilisateur": "memo"'
  - name: "Le système de fichiers est en lecture seule pour lui, sauf ses données"
    run: |-
      systemctl show memo -p ProtectSystem -p ReadWritePaths -p NoNewPrivileges | sort | paste -sd' '
    expect:
      equals: "NoNewPrivileges=yes ProtectSystem=strict ReadWritePaths=/srv/memo/data"
hints:
  - "Après toute modification de l'unité : sudo systemctl daemon-reload, puis restart."
  - "systemctl status memo et journalctl -u memo -n 30 disent pourquoi un service ne démarre pas."
---

Crée `/etc/systemd/system/memo.service` avec ce contenu :

```ini
[Unit]
Description=Mémo, l'API de notes du serveur
After=network.target

[Service]
User=memo
Group=memo
WorkingDirectory=/srv/memo/app
Environment=MEMO_PORT=8080 MEMO_DATA_DIR=/srv/memo/data
ExecStart=/usr/bin/python3 /srv/memo/app/memo.py
Restart=on-failure
RestartSec=2

# Durcissement : un bac à sable sans conteneur
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths=/srv/memo/data
ProtectHome=yes
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
```

```bash
sudo nano /etc/systemd/system/memo.service     # colle l'unité, Ctrl+O puis Ctrl+X
sudo systemctl daemon-reload
sudo systemctl enable --now memo
systemctl status memo --no-pager
curl -s http://127.0.0.1:8080/sante; echo
systemd-analyze security memo --no-pager | tail -1
```

Ajoute une note : elle est écrite dans `/srv/memo/data`, le seul dossier où Mémo a le droit d'écrire.

```bash
curl -s -X POST http://127.0.0.1:8080/notes -H 'Content-Type: application/json' -d '{"texte": "Premier service systemd"}'
```
