Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Le même `memo.py` pour les deux instances : seules les variables d'environnement changent.
- Le durcissement de Mémo est repris tel quel, avec `ReadWritePaths` sur les seules données d'`equipe`.
- Le script de sauvegarde n'est pas copié : le service du timer le réutilise avec d'autres variables.

## Les fichiers

`/etc/systemd/system/memo-equipe.service` :

```ini
# Solution de référence du projet final Linux (le cours n'en donne pas : le banc en a une)
[Unit]
Description=Mémo de l'équipe pédagogique
After=network.target

[Service]
User=equipe
Group=equipe
WorkingDirectory=/srv/memo/app
Environment=MEMO_PORT=8081 MEMO_DATA_DIR=/srv/equipe/data
ExecStart=/usr/bin/python3 /srv/memo/app/memo.py
Restart=on-failure
RestartSec=2
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths=/srv/equipe/data
ProtectHome=yes
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
```

`/etc/nginx/sites-available/equipe` :

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name equipe.localhost;

    access_log /var/log/nginx/equipe.access.log;
    error_log  /var/log/nginx/equipe.error.log;

    location / {
        proxy_pass http://127.0.0.1:8081;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

`/etc/systemd/system/memo-equipe-sauvegarde.service` :

```ini
[Unit]
Description=Sauvegarde des données du Mémo de l'équipe

[Service]
Type=oneshot
User=equipe
Group=equipe
Environment=MEMO_DATA_DIR=/srv/equipe/data MEMO_BACKUP_DIR=/srv/equipe/sauvegardes
ExecStart=/usr/local/bin/memo-sauvegarde
```

`/etc/systemd/system/memo-equipe-sauvegarde.timer` :

```ini
[Unit]
Description=Sauvegarde quotidienne du Mémo de l'équipe

[Timer]
OnCalendar=*-*-* 03:30:00
Persistent=true
RandomizedDelaySec=15min

[Install]
WantedBy=timers.target
```
