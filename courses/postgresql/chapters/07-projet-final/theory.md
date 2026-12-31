## Pourquoi monter de version

Chaque version majeure de PostgreSQL est maintenue **cinq ans**. Au-delà, plus de correctifs de sécurité. Une montée de version majeure n'est pas un simple changement d'image : le format des fichiers change, une base 17 ne démarre pas avec PostgreSQL 18.

## Les deux méthodes

| Méthode | Principe | Coupure |
|---|---|---|
| `pg_dump` puis restauration | on sauvegarde en logique, on recharge dans la nouvelle version | le temps du dump et de la restauration |
| `pg_upgrade` | convertit les fichiers sur place | courte, mais plus délicate en conteneur |

Pour une base de cette taille, la sauvegarde logique est la plus sûre et la plus simple : c'est celle du projet.

## Le piège de l'image 18

L'image officielle `postgres:18` a **changé l'emplacement des données** : `PGDATA` vaut `/var/lib/postgresql/18/docker`, et le volume se monte sur `/var/lib/postgresql` (le dossier parent). Avec le volume sur l'ancien chemin `/var/lib/postgresql/data`, le conteneur **refuse de démarrer**, et ses journaux expliquent pourquoi :

```text
The suggested container configuration for 18+ is to place a single mount
at /var/lib/postgresql which will then place PostgreSQL data in a
subdirectory, allowing usage of "pg_upgrade --link" without mount point
boundary issues.
```

Le réflexe devant un conteneur qui ne démarre pas : `docker compose logs <service>`, avant de chercher ailleurs.

```yaml
  db18:
    image: postgres:18-alpine
    volumes:
      - pg_data18:/var/lib/postgresql        # et non plus …/data
```

Lire les notes de version (*release notes*) de l'image avant une montée de version n'est pas une option.

## Le plan

1. la nouvelle instance 18 à côté de l'ancienne, sur son propre volume ;
2. **les rôles d'abord** (`pg_dumpall --globals-only`), sinon les droits ne se restaurent pas ;
3. la base (`pg_dump -Fc` puis `pg_restore`) ;
4. **vérifier** : nombre de lignes, rôles, droits, réglages des rôles, extensions ;
5. écrire le compte rendu, avec les chiffres.

L'ancienne instance reste là, arrêtée mais intacte : c'est le retour arrière.
