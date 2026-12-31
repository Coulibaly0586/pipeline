## La démarche

On ne touche à rien avant de savoir ce qu'on a. Les sommes de contrôle disent si les fichiers sont arrivés intacts ; seule une relecture complète dit si leur contenu est bon ; la version, enfin, décide du serveur à installer.

## Ce que montre le bucket

- `sha256sum -c` : tout est `OK`, sauf **un segment de WAL** absent (`FAILED open or read`). Le journal de l'hébergeur explique pourquoi : à 11 h 58, rclone a échoué sur un fichier, sans nouvelle tentative.
- Le dump de la **dernière nuit** passe `sha256sum -c` et même `pg_restore --list`, mais la relecture complète échoue : `could not read from input file: end of file`. Il est **tronqué** : le disque des sauvegardes était plein (`No space left on device`, 2 h 03), et le cron a quand même rendu « code 0 ». La somme de contrôle est juste parce qu'elle a été calculée **sur le fichier déjà tronqué**.
- Le dump de l'**avant-veille** se relit en entier : il est utilisable, mais il a plus d'un jour de retard.
- La sauvegarde de base date de la dernière nuit, et `PG_VERSION` vaut **17** : le `LISEZMOI` (PostgreSQL 16) est périmé.

## Un inventaire possible

```markdown
# Inventaire du bucket ardoise-sauvegardes

| Sauvegarde | Vérifié | Verdict |
|---|---|---|
| quotidien/ardoise-<avant-veille>.dump | sha256 OK, relu en entier | utilisable (plus d'un jour de retard) |
| quotidien/ardoise-<veille>.dump | sha256 OK, --list OK, relecture : fin de fichier inattendue | **inutilisable** : tronqué (disque plein à 2 h 03) |
| base/base.tar.gz (pg_basebackup de la dernière nuit) | sha256 OK, PG_VERSION = 17 | utilisable : point de départ de la reprise |
| wal/ | 000000010000000000000004 manquant (échec rclone à 11 h 58) | incomplet : rejouable jusqu'au trou seulement |

Version à installer : **PostgreSQL 17** (et non 16, comme le dit le LISEZMOI de 2023).
Faux dans le LISEZMOI : la version (16), et « pg_restore du dernier dump, ça suffit ».
```

## Les commandes

```bash
cd ~/ardoise/hors-site && sha256sum -c SHA256SUMS; cd ..
tar -xzOf hors-site/base/base.tar.gz PG_VERSION
for f in hors-site/quotidien/*.dump; do
  docker run --rm -v "$PWD/hors-site:/hors-site:ro" postgres:17-alpine pg_restore -f /dev/null "/hors-site/quotidien/$(basename "$f")" \
    && echo "$f : relu en entier" || echo "$f : ÉCHEC de la relecture"
done
```

## Les erreurs fréquentes

- **S'arrêter à `sha256sum -c` ou à `pg_restore --list`** : le dump tronqué passe les deux.
- **Relire avec `postgres:16`** comme le dit le `LISEZMOI` : `unsupported version (1.16) in file header`, et on conclut à tort que **tous** les dumps sont cassés.
- **« Ranger » le bucket** (supprimer le dump cassé, corriger le `LISEZMOI`) : on détruit des preuves, et on ne peut plus montrer que la copie est restée intacte.
