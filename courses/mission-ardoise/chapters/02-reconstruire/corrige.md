## La démarche

On part de ce qui récupère le plus de données : la sauvegarde de base de la nuit, plus les WAL. Le dump de l'avant-veille reste un plan de secours. On vérifie ensuite la base comme l'application la verra, et on change le seul secret qui vivait sur le serveur détruit.

## Ce qui se passe à la reprise

```text
LOG:  starting backup recovery with redo LSN 0/2000028 …
LOG:  restored log file "000000010000000000000003" from archive
LOG:  redo done at 0/3…
LOG:  selected new timeline ID: 2
LOG:  archive recovery complete
```

PostgreSQL a rejoué le segment `…03`, a demandé `…04`, que `restore_command` n'a pas trouvé, et **s'est arrêté là**, sans erreur. Le segment `…05`, pourtant présent, ne sert à rien : on ne saute pas un trou dans le WAL. Résultat : **1 200 notes**, la plus récente d'hier vers 9 h 58.

## Les commandes

```bash
cd ~/ardoise
# compose.yaml de l'étape (postgres:17-alpine, restore_command, ./hors-site:/hors-site:ro)
docker compose run --rm --no-deps --entrypoint sh db \
  -c 'tar -xzf /hors-site/base/base.tar.gz -C "$PGDATA" && touch "$PGDATA/recovery.signal"'
docker compose up -d --wait db
docker compose exec -T db psql -U postgres -d ardoise -tAc "SELECT pg_is_in_recovery(), count(*) FROM notes"

echo "ARDOISE_APP_PASSWORD=$(openssl rand -hex 16)" > .env
set -a; . ./.env; set +a
echo "ALTER ROLE ardoise_app PASSWORD :'mdp';" | docker compose exec -T db psql -U postgres -d ardoise -v mdp="$ARDOISE_APP_PASSWORD"
```

## Les erreurs fréquentes

- **`postgres:16`**, comme le dit le `LISEZMOI` : la base refuse de démarrer (`database files are incompatible with server`). On a la réponse depuis l'inventaire : `PG_VERSION` vaut 17.
- **Démarrer la base avant le `tar`** : l'image initialise une base vide dans le volume. La sauvegarde décompressée par-dessus se mélange à ces fichiers. On repart de `docker compose down -v`.
- **Oublier `recovery.signal`** : PostgreSQL démarre sur l'état de la sauvegarde de base, sans rejouer le moindre WAL. Il manque la matinée.
- **Restaurer le dump de l'avant-veille** parce que « c'est plus simple » : 1 000 notes au lieu de 1 200, une journée et demie perdue pour rien.
- **Vérifier le mot de passe depuis le conteneur de la base** (`exec … psql`, même avec `-h 127.0.0.1`) : l'image y fait confiance aux connexions locales (`trust` dans `pg_hba.conf`), et l'ancien mot de passe semble encore « marcher ». On teste depuis un autre conteneur, par le réseau, comme l'application.
