## systemd, le chef d'orchestre

**systemd** (PID 1) démarre le système puis **supervise les services** : il les lance au boot dans le bon ordre, les relance s'ils plantent, collecte leurs journaux et limite leurs ressources. Chaque service est décrit par une **unité**, un fichier texte.

| Commande | Rôle |
|---|---|
| `systemctl status memo` | état, PID, dernières lignes du journal |
| `systemctl start` / `stop` / `restart memo` | maintenant |
| `systemctl enable --now memo` | au boot **et** maintenant |
| `systemctl daemon-reload` | relire les unités après modification |
| `systemctl cat memo` | afficher l'unité utilisée |

Tes unités vont dans **`/etc/systemd/system/`** ; celles des paquets sont dans `/usr/lib/systemd/system/` (ne pas les modifier : `systemctl edit` crée une surcharge).

## Anatomie d'une unité

```ini
[Unit]        # description et dépendances (After=, Wants=)
[Service]     # comment lancer : ExecStart=, User=, Restart=, Environment=
[Install]     # quand l'activer : WantedBy=multi-user.target (démarrage normal)
```

`Restart=on-failure` relance le service s'il s'arrête en erreur ou est tué par un signal ; `RestartSec=` fixe le délai.

## Le durcissement

systemd sait enfermer un service dans un bac à sable, sans conteneur :

| Option | Effet |
|---|---|
| `NoNewPrivileges=yes` | le service ne peut jamais gagner de privilèges (setuid ignoré) |
| `ProtectSystem=strict` | tout le système de fichiers en **lecture seule**… |
| `ReadWritePaths=/srv/memo/data` | … sauf ce dossier |
| `ProtectHome=yes` | `/home` invisible |
| `PrivateTmp=yes` | un `/tmp` privé |

`systemd-analyze security memo` note l'exposition d'un service de 0 (sûr) à 10.

## journald

La sortie standard d'un service part dans **journald** :

```bash
journalctl -u memo              # tout le journal de Mémo
journalctl -u memo -f           # en direct
journalctl -u memo --since "10 min ago" -p warning
```

> 💡 Pour lire les journaux système sans sudo, il faut être dans le groupe `adm` ou `systemd-journal` (c'est le cas de l'utilisateur créé à l'installation d'Ubuntu).
