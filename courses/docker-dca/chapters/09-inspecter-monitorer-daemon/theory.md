## Les 3 niveaux d'inspection

| Niveau | Outil | Ce qu'on y voit |
|---|---|---|
| 1. Logs du **daemon lui-même** | `journalctl -u docker` | erreurs de démarrage, config invalide, réseau, pulls |
| 2. **État** du moteur | `docker info` | version, drivers, nombre de conteneurs et d'images, warnings |
| 3. **Métriques** | Prometheus sur `:9323/metrics` | compteurs chiffrés pour un outil de supervision |

Bonus : **`docker events`**, le flux en direct de tout ce qui se passe (create, start, die, pull…).

## Activer les métriques

```json
"metrics-addr": "127.0.0.1:9323"
```

- `127.0.0.1` : accessible seulement en local (sécurité). `0.0.0.0` si Prometheus est sur une autre machine.

> ⚠️ **Piège d'examen** : d'anciens supports indiquent qu'il faut aussi `"experimental": true`. C'était vrai sur les vieilles versions ; **depuis Docker 20.10, ce n'est plus nécessaire**.

## Lire `docker info`

- **Client** : version de la CLI, plugins (buildx, compose).
- **Server** : conteneurs (Running / Paused / Stopped), images, version.
- **Storage Driver**, **Logging Driver**, **Cgroup Driver** (systemd), **Cgroup Version** (2).
- **Docker Root Dir**, **Debug Mode**, **Live Restore Enabled**, **Insecure Registries**.
- Les **WARNING** tout en bas : à lire absolument (par exemple, pas de limite de swap).

Mode debug à chaud : `"debug": true` dans `daemon.json`, puis `sudo systemctl reload docker`.
