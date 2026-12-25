Docker capture tout ce que l'application écrit sur **stdout / stderr**. Règle d'or : dans un conteneur, l'application **écrit ses logs sur la sortie standard**, pas dans un fichier. Le **logging driver** décide ensuite **où** ils partent.

| Driver | Destination | `docker logs` marche ? |
|---|---|---|
| `json-file` | fichiers JSON locaux (**défaut**) | ✅ |
| `local` | fichiers compressés optimisés | ✅ |
| `journald` | journal systemd (`journalctl`) | ✅ |
| `syslog`, `gelf`, `fluentd` | serveur distant | ✅ (« dual logging » depuis 20.10) |
| `splunk`, `awslogs`, `gcplogs` | plateformes externes | ✅ (dual logging) |
| `none` | nulle part | ❌ |

> ⚠️ **`json-file` sans limite grossit à l'infini.** Next.js et Strapi peuvent être bavards : disque saturé, serveur en panne. Toujours `max-size` et `max-file` (rotation).

Les logs sont dans `/var/lib/docker/containers/<id>/<id>-json.log`.

## Deux niveaux de configuration

1. **Global** : `daemon.json` (`log-driver`, `log-opts`), pour les nouveaux conteneurs.
2. **Par conteneur** : `docker run --log-driver … --log-opt …` (ou `logging:` dans Compose). **C'est lui qui gagne.**

```yaml
# Plus tard, dans le Compose de Nourri
    logging:
      driver: json-file
      options: { max-size: "10m", max-file: "3" }
```
