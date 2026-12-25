## Le reverse proxy

```
Internet ──► nginx :80 (0.0.0.0) ──► Mémo :8080 (127.0.0.1)
```

nginx reçoit toutes les requêtes et les **relaie** à l'application. Il s'occupe de ce qu'elle fait mal : HTTPS, compression, fichiers statiques, limites de débit, journaux, plusieurs applications derrière un seul port. C'est le rôle que joue Traefik dans le cours Docker.

## La configuration de nginx (Debian / Ubuntu)

| Emplacement | Rôle |
|---|---|
| `/etc/nginx/nginx.conf` | configuration principale |
| `/etc/nginx/sites-available/` | un fichier par site |
| `/etc/nginx/sites-enabled/` | des **liens** vers les sites activés |
| `/var/log/nginx/` | `access.log`, `error.log` |

(Sur Rocky / Alma : un fichier par site dans `/etc/nginx/conf.d/*.conf`.)

```bash
sudo nginx -t                 # valider AVANT de recharger
sudo systemctl reload nginx   # recharge sans couper les connexions en cours
```

Les en-têtes `X-Real-IP` et `X-Forwarded-For` transmettent l'adresse du vrai client : sans eux, l'application ne voit que `127.0.0.1`.

## Diagnostiquer, couche par couche

Quand « le site ne marche pas », on remonte les couches, **dans l'ordre** :

| Couche | Question | Commande |
|---|---|---|
| Interface | la machine a-t-elle une adresse ? | `ip -br a`, `ip route` |
| Réseau | la cible répond-elle ? | `ping`, `traceroute`, `mtr` |
| Nom | le nom donne-t-il la bonne adresse ? | `getent hosts nom`, `dig nom` |
| Port | quelqu'un écoute-t-il ? | `ss -ltnp`, `nc -zv hôte port` |
| Application | que répond le service ? | `curl -v`, journaux |

> 💡 Une **502 Bad Gateway** de nginx veut presque toujours dire : nginx va bien, mais l'application derrière ne répond pas. Regarde `systemctl status memo` avant de toucher à nginx.
