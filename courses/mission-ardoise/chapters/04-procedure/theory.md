## Ce qui a pris du temps hier

Le RTO réel d'Ardoise se compte en heures, et presque rien n'était de la technique : chercher où étaient les sauvegardes, découvrir lesquelles marchaient, trouver la bonne version, se rappeler la syntaxe de `restore_command`. Une restauration **déjà écrite et déjà rejouée** supprime tout ça.

## Un script de restauration

Il doit pouvoir être lancé par quelqu'un qui n'a jamais vu le système, un jour de stress :

- il part **uniquement** du bucket (et de `compose.yaml`) : rien qui n'existe que sur l'ancien serveur ;
- il **vérifie** ce qu'il fait : sommes de contrôle avant, nombre de lignes et donnée la plus récente après ;
- il **mesure** sa durée ;
- il **refuse** d'écraser une base existante, pour ne jamais restaurer par erreur par-dessus la production ;
- il s'arrête à la première erreur (`set -euo pipefail`), avec un message clair.

## Rejouer sans toucher à la production

Docker Compose isole les projets par leur **nom** : `docker compose -p essai …` crée ses propres conteneurs, réseaux et volumes (`essai_ardoise_data`), à côté de ceux de `ardoise`. Seuls les ports publiés peuvent entrer en conflit : on les rend paramétrables.

```yaml
ports:
  - "127.0.0.1:${PORT:-5440}:5432"
```

```bash
COMPOSE_PROJECT_NAME=essai PORT=5441 docker compose up -d
docker compose -p essai down -v         # et l'essai disparaît, volume compris
```

## Mesurer le RTO

Le RTO technique, c'est la durée du script, de son lancement à la base vérifiée. Le **RTO réel** d'un incident ajoute tout le reste : le temps de s'apercevoir de la panne, de décider, de trouver un serveur, de prévenir. On donne les deux, sans confondre :

| Mesure | Exemple |
|---|---|
| RTO technique (script, mesuré) | 40 s |
| RTO réel de l'incident (de 14 h 37 à la base vérifiée) | 19 h |

## La procédure

Le script ne remplace pas une page de procédure : où trouver le bucket et ses accès, quelle machine utiliser, qui prévenir, comment vérifier, que faire si le script échoue. Une procédure se teste comme un script : quelqu'un d'autre la suit, et on corrige ce qui l'a fait hésiter.
