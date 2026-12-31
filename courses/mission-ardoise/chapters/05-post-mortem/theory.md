## L'incendie n'est pas la cause

Un datacenter qui brûle, ça arrive (OVHcloud, Strasbourg, mars 2021) : c'est le **déclencheur**. Les causes de la perte de données sont ailleurs, dans ce que le système permettait :

- une sauvegarde peut rendre « code 0 » avec un fichier tronqué, et **rien ne relit** le fichier ;
- un transfert peut échouer **sans nouvelle tentative ni alerte** ;
- les sauvegardes et le serveur étaient au **même endroit** jusqu'à la copie nocturne : une partie de la journée n'existait qu'en un seul exemplaire ;
- la procédure de restauration **n'avait jamais été jouée**, et sa documentation était fausse.

Chacune de ces causes existait depuis des mois. L'incendie les a seulement rendues visibles.

## Sans reproche

« Julien aurait dû tester les restaurations » est vrai, inutile, et injuste : personne ne lui avait demandé, rien ne l'y obligeait, et il est parti. Un post-mortem décrit **le système** qui a permis l'erreur, pour le changer :

| Reproche | Fait, et ce que le système permettait |
|---|---|
| « Personne n'a vérifié les sauvegardes. » | Aucun contrôle automatique ne relisait les dumps ni la continuité des WAL. |
| « L'admin a mal configuré rclone. » | La synchronisation ne réessayait pas, et ses échecs n'alertaient personne. |
| « La doc était fausse. » | La documentation n'était relue par aucun exercice de restauration. |

## La règle 3-2-1, et sa vérification

La règle classique : **3** copies des données, sur **2** supports différents, dont **1** hors site. Ardoise la respectait presque, sur le papier. Ce qui manquait, c'est la quatrième partie, qu'on ajoute aujourd'hui : **0 erreur à la vérification**, contrôlée automatiquement.

Un vérificateur de sauvegardes, lancé chaque jour, avec un code de sortie qu'une supervision peut suivre :

- les sommes de contrôle (rien ne manque, rien n'a changé) ;
- chaque dump **relu en entier** (`pg_restore -f /dev/null`) ;
- les archives WAL **continues** depuis la dernière sauvegarde de base : aucun numéro de segment ne manque ;
- l'âge de la dernière sauvegarde.

Et, régulièrement, une **vraie restauration**, chronométrée, comme celle du jalon 4.

## Les numéros de segments

Un nom de segment de WAL fait 24 caractères hexadécimaux : la ligne temporelle (8), puis le numéro du segment, en deux parties de 8. Dans une même ligne temporelle et pour des segments de 16 Mo, on vérifie la continuité en convertissant les 16 derniers caractères en nombre :

```bash
for f in hors-site/wal/000000010000000000000003 hors-site/wal/000000010000000000000005; do
  n=$(basename "$f"); echo "$n -> $(( 16#${n:8:8} * 256 + 16#${n:16:8} ))"
done
```

Deux numéros qui ne se suivent pas signalent un trou.
