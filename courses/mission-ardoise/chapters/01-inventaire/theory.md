## Une sauvegarde qu'on n'a jamais restaurée

Une sauvegarde n'a de valeur que le jour où on la restaure. Tant qu'on ne l'a pas fait, on a seulement **des fichiers**, et une hypothèse sur leur contenu. Les mauvaises surprises classiques :

- **le fichier est incomplet** : disque plein pendant le `pg_dump`, transfert interrompu. Le script a pourtant rendu « code 0 », parce qu'il vérifiait la commande, pas le résultat ;
- **il manque un morceau** : une sauvegarde physique sans tous ses segments de WAL ne se rejoue que jusqu'au premier trou ;
- **la version ne correspond pas** : un dump de PostgreSQL 17 ne se relit pas avec les outils de la 16, et une sauvegarde physique ne démarre **qu'avec la même version majeure** ;
- **la documentation est fausse** : écrite une fois, jamais mise à jour.

## Trois niveaux de vérification

| Vérification | Ce qu'elle prouve | Ce qu'elle ne prouve pas |
|---|---|---|
| `sha256sum -c SHA256SUMS` | les fichiers sont arrivés tels qu'ils étaient au départ, et aucun ne manque | que leur contenu était bon au départ |
| `pg_restore --list fichier.dump` | l'en-tête et la table des matières sont lisibles | que les **données** sont toutes là : la table des matières est au début du fichier |
| `pg_restore -f /dev/null fichier.dump` | le fichier se relit **en entier**, jusqu'au dernier octet | que la restauration réelle passera (rôles, droits) : seule une vraie restauration le prouve |

La relecture complète coûte quelques secondes ; c'est le minimum avant de déclarer une sauvegarde « bonne ».

## La version d'une sauvegarde

- Un **dump** (`pg_dump -Fc`) porte dans son en-tête la version de son format ; `pg_restore` refuse un format plus récent que lui (`unsupported version (1.16) in file header`). On le relit donc avec **la même version de PostgreSQL ou une plus récente**.
- Une **sauvegarde physique** (`pg_basebackup`) contient le fichier `PG_VERSION` : le nouveau serveur doit avoir **exactement** cette version majeure.

```bash
tar -xzOf base.tar.gz PG_VERSION
```

## Ne rien abîmer

Pendant un incident, la seule copie des données mérite plus de précautions que tout le reste :

- on la **monte en lecture seule** (`:ro`) dans les conteneurs ;
- on ne « répare » rien à l'intérieur : on travaille sur des copies, ailleurs ;
- les sommes de contrôle permettent de prouver, à la fin, qu'on n'y a pas touché.

## La main courante

Comme pour tout incident : un fichier, une ligne par constat ou par action, **avec l'heure**, au fil de l'eau. Le post-mortem se construira dessus, et la durée réelle de la reprise aussi.
