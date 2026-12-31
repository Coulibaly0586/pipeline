## Choisir son point de départ

Avec l'inventaire, le choix est simple :

| Point de départ | Données récupérées |
|---|---|
| le dump de l'avant-veille | tout, jusqu'à l'avant-veille à 2 h. Plus d'une journée et demie perdue |
| le dump de la veille | rien : il est tronqué |
| la sauvegarde de base de la nuit + les WAL archivés | tout, jusqu'à la nuit, **plus** tout ce que les WAL contiennent ensuite, jusqu'au premier trou |

La sauvegarde physique gagne. C'est la même mécanique que la restauration à un instant donné du cours PostgreSQL, sans instant cible : PostgreSQL rejoue **tous** les WAL qu'il trouve, puis s'arrête.

## La reprise, pas à pas

1. un **volume vide**, et la sauvegarde de base décompressée dedans ;
2. un fichier `recovery.signal` dans le répertoire de données : au démarrage, PostgreSQL passe en **récupération d'archive** ;
3. `restore_command` : la commande qui va chercher chaque segment demandé (`cp /hors-site/wal/%f %p`) ;
4. PostgreSQL rejoue les segments dans l'ordre. Quand `restore_command` échoue (le segment n'existe pas), il **s'arrête là**, change de ligne temporelle (`selected new timeline ID: 2`), supprime `recovery.signal`, et devient une base normale.

```bash
docker compose run --rm --no-deps --entrypoint sh db \
  -c 'tar -xzf /hors-site/base/base.tar.gz -C "$PGDATA" && touch "$PGDATA/recovery.signal"'
docker compose up -d db
docker compose logs db | grep -E 'restored log file|redo done|archive recovery complete'
```

> Le volume n'étant pas vide, l'image officielle ne réinitialise rien et ignore `POSTGRES_PASSWORD` : les rôles et leurs mots de passe sont **ceux de l'ancien serveur**, restaurés avec le reste.

Un segment manquant au milieu ne fait pas échouer la reprise : elle **s'arrête en silence** avant lui, et tout ce qui suit est perdu, même si les segments suivants sont là. D'où l'importance de lire les journaux, et de mesurer ce qu'on a récupéré.

## Avant d'annoncer « c'est reparti »

Une base qui démarre n'est pas forcément une base complète. Avant de rouvrir :

- la base est **sortie de la récupération** : `SELECT pg_is_in_recovery()` vaut `f` ;
- les **volumes** de données sont plausibles : nombre de lignes par table, par client ;
- la **donnée la plus récente** : `max(cree_le)`, à comparer avec l'heure de l'incident ;
- l'**application** se connecte, avec son propre rôle, comme elle le fera en production.

## Le mot de passe applicatif

Le mot de passe de `ardoise_app` vivait sur le serveur détruit (fichier de configuration de l'application). Des disques « détruits » finissent parfois revendus, ou récupérés par un assureur : on considère ce secret comme **compromis**, et on le change avant de rouvrir.

```sql
ALTER ROLE ardoise_app PASSWORD '…';
```

Le nouveau mot de passe va dans `.env` (jamais dans `compose.yaml`, ni dans Git).
