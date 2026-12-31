---
title: restaurer.sh
points: 60
checks:
  - name: "Le port publié se règle par une variable (PORT)"
    run: |-
      grep -cE '\$\{PORT(:-[0-9]+)?\}' compose.yaml
    expect:
      gt: 0
  - name: "restaurer.sh est exécutable, et sa syntaxe est valide"
    run: |-
      test -x restaurer.sh && bash -n restaurer.sh && echo ok
    expect:
      equals: "ok"
  - name: "Il refuse de restaurer par-dessus une base existante (ici, la production)"
    run: |-
      ./restaurer.sh ardoise 5440 > /dev/null 2>&1 && echo "a écrasé" || echo refusé
    expect:
      equals: "refusé"
  - name: "Rejoué dans un projet neuf : restauration vérifiée, 1200 notes, avec sa durée"
    run: |-
      grep -cE 'restauration vérifiée : 1200 notes.* [0-9]+ s' livrables/essai.log
    expect:
      gt: 0
  - name: "La production n'a pas bougé, et l'essai a été rangé"
    run: |-
      echo "$(docker compose exec -T db psql -U postgres -d ardoise -tAc 'SELECT count(*) FROM notes') $(docker volume ls -q | grep -c '^essai_' || true)"
    expect:
      equals: "1200 0"
hints:
  - "Le nom du volume d'un projet : <projet>_ardoise_data. docker volume inspect échoue s'il n'existe pas."
  - "COMPOSE_PROJECT_NAME et PORT, exportés dans le script, valent pour toutes les commandes docker compose qui suivent."
  - "Après l'essai : docker compose -p essai down -v."
---

Rends le port de `compose.yaml` paramétrable, pour pouvoir rejouer la restauration à côté de la production :

```yaml
    ports:
      - "127.0.0.1:${PORT:-5440}:5432"
```

Écris `~/ardoise/restaurer.sh`, qui reconstruit la base depuis le bucket dans le projet Compose de ton choix, et la vérifie :

```bash
#!/usr/bin/env bash
# restaurer.sh <projet> <port> : reconstruit la base d'Ardoise depuis hors-site/ dans un projet Compose neuf
set -euo pipefail
cd "$(dirname "$0")"
projet="${1:?usage : restaurer.sh <projet> <port>}"
port="${2:?usage : restaurer.sh <projet> <port>}"
export COMPOSE_PROJECT_NAME="$projet" PORT="$port"
debut=$SECONDS

if docker volume inspect "${projet}_ardoise_data" > /dev/null 2>&1; then
  echo "le volume ${projet}_ardoise_data existe déjà : je ne restaure pas par-dessus" >&2
  exit 1
fi
(cd hors-site && sha256sum --quiet -c SHA256SUMS) || echo "attention : le bucket est incomplet (voir ci-dessus)" >&2

docker compose run --rm --no-deps --entrypoint sh db \
  -c 'tar -xzf /hors-site/base/base.tar.gz -C "$PGDATA" && touch "$PGDATA/recovery.signal"'
docker compose up -d --wait db
until [ "$(docker compose exec -T db psql -U postgres -d ardoise -tAc 'SELECT pg_is_in_recovery()' 2> /dev/null)" = f ]; do
  (( SECONDS - debut < 300 )) || { echo "la base n'est pas sortie de la récupération" >&2; exit 1; }
  sleep 2
done
bilan=$(docker compose exec -T db psql -U postgres -d ardoise -tAc "SELECT count(*) || ' notes, la plus récente du ' || max(cree_le) FROM notes")
echo "restauration vérifiée : $bilan, en $(( SECONDS - debut )) s"
```

Rejoue-le dans un projet neuf, **en le chronométrant**, garde sa sortie, puis range l'essai :

```bash
cd ~/ardoise
chmod +x restaurer.sh
./restaurer.sh essai 5441 2>&1 | tee livrables/essai.log
docker compose -p essai down -v
```

Vérifie aussi qu'il refuse de restaurer sur la production : `./restaurer.sh ardoise 5440` doit s'arrêter tout de suite.
