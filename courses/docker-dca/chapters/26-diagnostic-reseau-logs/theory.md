## Deux niveaux de logs

| Niveau | Commande | Ce qu'on y trouve |
|---|---|---|
| **Conteneur** | `docker logs <c>` | ce qu'écrit **l'application** : connexion refusée, délai dépassé, `ECONNREFUSED`, `ENOTFOUND` |
| **Daemon** | `journalctl -u docker` | ce qu'écrit **Docker Engine** : création de réseau, conflit de port, erreurs système |

## Les erreurs réseau les plus fréquentes

| Symptôme | Message typique | Cause | Diagnostic / solution |
|---|---|---|---|
| un service ne trouve pas l'autre | `getaddrinfo ENOTFOUND strapi`, `bad address` | pas de réseau commun, mauvais nom, bridge par défaut | `docker network inspect`, `docker network connect` |
| port déjà utilisé | `Bind for 0.0.0.0:3000 failed: port is already allocated` | un autre conteneur ou processus a le port | `ss -tlnp \| grep :3000`, changer le port hôte |
| joignable par nom, mais refus | `ECONNREFUSED 172.18.0.3:1337` | l'application n'écoute pas encore, ou écoute sur 127.0.0.1 | `docker logs`, `HOST=0.0.0.0` |
| pas d'Internet | `EAI_AGAIN` | réseau `--internal`, DNS de l'hôte | `docker exec c cat /etc/resolv.conf` |

> ⚠️ **ENOTFOUND** et **ECONNREFUSED** ne racontent pas la même histoire : le premier dit « je ne trouve pas ce nom » (problème de réseau ou de DNS), le second « j'ai trouvé la machine, mais personne n'écoute » (problème d'application).

## La méthode, du haut vers le bas

1. Le conteneur tourne-t-il ? → `docker ps -a`, `docker logs`
2. Est-il sur le bon réseau ? → `docker inspect`, `docker network inspect`
3. Le nom se résout-il ? → `nslookup` depuis le conteneur **client**
4. Le port répond-il ? → `nc -zv strapi 1337`, `wget`
5. Côté Docker ? → `journalctl -u docker`
