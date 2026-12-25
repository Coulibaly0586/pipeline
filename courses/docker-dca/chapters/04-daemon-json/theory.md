**`/etc/docker/daemon.json`** est le fichier de configuration central du daemon. Il n'existe pas par défaut.

> ⚠️ C'est du **JSON strict** : une virgule en trop et **le daemon ne démarre plus**. On valide toujours avant d'appliquer. Et on ne définit jamais la même option dans `daemon.json` **et** dans la commande `dockerd` de l'unité systemd : conflit, refus de démarrer.

## Les options essentielles

| Option | Rôle | Exemple |
|---|---|---|
| `data-root` | où sont stockés images, volumes, conteneurs | `"/data/docker"` |
| `storage-driver` | gestion des layers (chapitre 05) | `"overlay2"` |
| `log-driver`, `log-opts` | destination et limite des logs (chapitre 06) | `json-file`, `max-size` |
| `live-restore` | les conteneurs **continuent de tourner** quand le daemon redémarre | `true` |
| `dns` | DNS par défaut des conteneurs (chapitre 25) | `["1.1.1.1"]` |
| `metrics-addr` | métriques Prometheus (chapitre 09) | `"127.0.0.1:9323"` |
| `insecure-registries` | registres HTTP autorisés (chapitre 16) | `["192.168.1.10:5000"]` |

## Reload ou restart ?

| | `systemctl reload docker` | `systemctl restart docker` |
|---|---|---|
| Mécanisme | signal SIGHUP : le daemon relit sa config | arrêt puis relance de dockerd |
| Conteneurs | non interrompus | arrêtés… **sauf avec `live-restore: true`** |
| Options appliquées | seulement certaines : `live-restore`, `debug`, `labels`, `insecure-registries`, `registry-mirrors`… | toutes |

- `data-root`, `storage-driver`, `log-driver` exigent un **restart**.
- `log-opts` ne s'applique qu'aux conteneurs **créés après**.

## Valider avant d'appliquer

```bash
sudo dockerd --validate --config-file=/etc/docker/daemon.json   # « configuration OK »
python3 -m json.tool /etc/docker/daemon.json                     # syntaxe JSON seule
```
