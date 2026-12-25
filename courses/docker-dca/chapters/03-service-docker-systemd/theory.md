**systemd** est le gestionnaire de services de Debian, Ubuntu et Red Hat. Deux actions à ne pas confondre :

- **`start`** : démarrer **maintenant** ;
- **`enable`** : démarrer **à chaque boot** ;
- `enable --now` : les deux.

Sans `enable`, après un redémarrage, **Docker ne revient pas**, et aucun conteneur de Nourri non plus.

Les unités concernées : `docker.service` (le daemon), `docker.socket` (réveille le daemon à la première connexion) et `containerd.service`.

## Docker démarré ne veut pas dire conteneurs démarrés

Un conteneur ne revient au boot que s'il a une **politique de redémarrage** :

| `--restart` | Comportement |
|---|---|
| `no` (défaut) | ne redémarre jamais |
| `on-failure[:N]` | seulement si le code de sortie n'est pas 0 |
| `always` | toujours, même s'il avait été arrêté à la main avant le reboot |
| `unless-stopped` | toujours, **sauf** si tu l'as arrêté à la main |

Dans le Compose final de Nourri, chaque service aura `restart: unless-stopped`.

## Personnaliser sans casser

On ne modifie jamais le fichier d'unité livré par le paquet (il serait écrasé à la mise à jour). On ajoute un **override** :

```bash
sudo systemctl edit docker      # crée /etc/systemd/system/docker.service.d/override.conf
sudo systemctl daemon-reload    # obligatoire après toute modification d'unité
sudo systemctl restart docker
```

> ⚠️ `sudo systemctl stop docker` ne suffit pas toujours : `docker.socket` relance le daemon à la première commande `docker`. Pour vraiment l'arrêter, arrête aussi `docker.socket`.
