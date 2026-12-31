## L'incident que pg_dump ne rattrape pas

16 h 42 : quelqu'un lance `DELETE FROM notes WHERE id <= 500` sur la production, en croyant être en recette. Le dernier `pg_dump` date de cette nuit : le restaurer, c'est **perdre toute la journée**. Il faut revenir à 16 h 41 et 59 secondes. C'est la **restauration à un instant précis** (*Point-In-Time Recovery*, PITR).

## Le WAL

Avant de modifier une donnée, PostgreSQL écrit la modification dans son **journal des transactions** (*Write-Ahead Log*, WAL), découpé en fichiers de 16 Mo. C'est ce qui lui permet de se relever après une coupure de courant : il rejoue le journal.

Si on **archive** chaque fichier de WAL au fur et à mesure, et qu'on a une **copie des fichiers** du serveur (une *sauvegarde de base*), on peut reconstruire la base à **n'importe quel instant** depuis cette copie : on part de la copie, et on rejoue le journal jusqu'à l'instant voulu.

```
sauvegarde de base (lundi 2 h)  +  WAL archivés  ──rejoués jusqu'à──►  16 h 41 min 59 s
```

## Activer l'archivage

```yaml
    command: >-
      postgres -c wal_level=replica -c archive_mode=on
      -c "archive_command=test ! -f /archives/%f && cp %p /archives/%f"
```

`%p` est le fichier à archiver, `%f` son nom. Le `test ! -f` refuse d'écraser une archive existante : un archivage qui écrase est un archivage qui peut détruire. `archive_mode` demande un redémarrage ; on vérifie ensuite dans `pg_stat_archiver` que l'archivage réussit (`failed_count` à 0).

Un fichier de WAL n'est archivé qu'une fois plein (16 Mo) : sur une base calme, on force le passage au suivant avec `SELECT pg_switch_wal();` (ou on règle `archive_timeout`).

## La sauvegarde de base

```bash
docker compose exec -T db pg_basebackup -U admin -D /archives/base -Ft -z -X fetch
```

`-Ft -z` : une archive tar compressée ; `-X fetch` : avec les WAL nécessaires pour qu'elle soit cohérente.

## Restaurer à un instant

On ne touche **jamais** à la production pour ça : on restaure dans une **autre instance**, sur un autre volume.

1. décompresser la sauvegarde de base dans un volume vide ;
2. créer le fichier `recovery.signal` : « démarre en mode restauration » ;
3. démarrer avec `restore_command` (où trouver les WAL archivés), `recovery_target_time` (l'instant) et `recovery_target_action=promote` (devenir une base normale une fois l'instant atteint).

Les journaux disent ce qui s'est passé : `recovery stopping before commit of transaction …`, puis `archive recovery complete`.

## Réparer la production

L'instance restaurée a les notes supprimées, mais **pas** ce qui a été écrit en production depuis 16 h 42. On ne la met donc pas à la place de la production : on y **copie les lignes manquantes** vers la production. Les deux ont raison, chacune pour sa période.
