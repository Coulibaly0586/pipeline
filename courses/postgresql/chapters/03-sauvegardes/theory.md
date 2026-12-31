## Deux familles de sauvegardes

| | Logique (`pg_dump`) | Physique (`pg_basebackup` + WAL) |
|---|---|---|
| contenu | des commandes SQL et des données, base par base | les fichiers du serveur, à l'octet près |
| restaurer | dans n'importe quelle version plus récente | dans la **même** version majeure |
| précision | l'instant du dump | **n'importe quel instant** (chapitre suivant) |
| usage | petites bases, migrations, copies | grosses bases, reprise après incident |

Ce chapitre traite de la sauvegarde logique, le prochain de la physique.

## pg_dump

```bash
docker compose exec -T db pg_dump -U admin -Fc memo > sauvegardes/memo-$(date +%Y%m%d-%H%M%S).dump
```

`-Fc` (format *custom*) : compressé, et `pg_restore` peut n'en restaurer qu'une partie, ou dans un autre ordre. Le dump est **cohérent** : il photographie la base à un instant, même si l'application écrit pendant ce temps.

> ⚠️ `pg_dump` ne sauvegarde **pas les rôles** : ils appartiennent au serveur, pas à la base. Une restauration sur un serveur neuf échoue alors sur chaque `GRANT … TO memo_app`. On les sauvegarde à part :

```bash
docker compose exec -T db pg_dumpall -U admin --globals-only > sauvegardes/globals-$(date +%Y%m%d-%H%M%S).sql
```

## Restaurer sans risque

On ne restaure **jamais** par-dessus la production pour « voir si ça marche » : on restaure dans une **autre base**, puis on compare.

```bash
docker compose exec -T db dropdb -U admin --if-exists memo_restauree
docker compose exec -T db createdb -U admin memo_restauree
docker compose exec -T db pg_restore -U admin -d memo_restauree < sauvegardes/memo-….dump
```

## Une sauvegarde non testée n'existe pas

Les sauvegardes « qui marchaient » et qui ne se restaurent pas le jour J sont un classique des post-mortems : fichier vide, tronqué, rôles manquants, mauvaise base. La seule preuve, c'est une **restauration réussie, vérifiée**. On l'automatise : un script qui restaure la dernière sauvegarde et compare le nombre de lignes avec la production.
