---
title: Vérifier avant d'annoncer
points: 40
checks:
  - name: "L'ancien mot de passe de ardoise_app ne fonctionne plus"
    run: |-
      docker compose run --rm --no-deps -e PGPASSWORD=ardoise-app-2019 --entrypoint psql db -h db -U ardoise_app -d ardoise -tAc "SELECT 1" > /dev/null 2>&1 && echo accepté || echo refusé
    expect:
      equals: "refusé"
  - name: "Le nouveau (dans .env) fonctionne, et l'application lit les notes"
    run: |-
      set -a; . ./.env; set +a; docker compose run --rm --no-deps -e PGPASSWORD="$ARDOISE_APP_PASSWORD" --entrypoint psql db -h db -U ardoise_app -d ardoise -tAc "SELECT count(*) FROM notes"
    expect:
      equals: "1200"
  - name: "verification.txt donne les notes par école et la note la plus récente"
    run: |-
      m=$(docker compose exec -T db psql -U postgres -d ardoise -tAc "SELECT to_char(max(cree_le) AT TIME ZONE 'UTC', 'HH24:MI') FROM notes"); echo "$(grep -c "$m" livrables/verification.txt) $(grep -ciE 'Jules-Ferry|Césaire|Curie' livrables/verification.txt)"
    expect:
      matches: '^[1-9][0-9]* [1-9][0-9]*$'
hints:
  - "psql n'interpole pas :'var' dans -c : passe la commande par l'entrée standard (echo \"…\" | psql -v mdp=…)."
  - "Teste depuis un autre conteneur (docker compose run … -h db), comme l'application : dans le conteneur de la base, l'image fait confiance aux connexions locales et à 127.0.0.1 (trust dans pg_hba.conf), sans demander de mot de passe."
---

Avant de dire à Karim que la base est revenue, vérifie-la comme l'application la verra. D'abord, ce qu'elle contient, gardé dans `livrables/verification.txt` :

```bash
cd ~/ardoise
docker compose exec -T db psql -U postgres -d ardoise -c "
  SELECT e.nom, count(n.id) AS notes, max(n.cree_le) AS derniere
  FROM ecoles e LEFT JOIN notes n ON n.ecole_id = e.id GROUP BY e.nom ORDER BY e.nom;" | tee livrables/verification.txt
docker compose exec -T db psql -U postgres -d ardoise -tAc "SELECT 'au total : ' || count(*) || ' notes, la plus récente du ' || max(cree_le) FROM notes" | tee -a livrables/verification.txt
```

Puis le mot de passe de l'application : il vivait sur le serveur détruit, considère-le comme compromis. Génère-en un nouveau dans `.env`, et applique-le :

```bash
echo "ARDOISE_APP_PASSWORD=$(openssl rand -hex 16)" > .env
set -a; . ./.env; set +a
echo "ALTER ROLE ardoise_app PASSWORD :'mdp';" | docker compose exec -T db psql -U postgres -d ardoise -v mdp="$ARDOISE_APP_PASSWORD"
docker compose run --rm --no-deps -e PGPASSWORD="$ARDOISE_APP_PASSWORD" --entrypoint psql db -h db -U ardoise_app -d ardoise -c "SELECT count(*) FROM notes"
```

Note dans la main courante : base vérifiée, mot de passe changé, l'heure. Karim peut redémarrer l'application avec le nouveau mot de passe.
