---
title: Le journal, et un champion qui change
points: 40
checks:
  - name: "Chaque prédiction est journalisée : l'entrée, la décision, et la version du modèle"
    run: |-
      curl -s -X POST -H 'Content-Type: application/json' -d '{"age": 57, "ville": "Man", "secteur_activite": "Artisanat", "revenu_mensuel_fcfa": 210000, "montant_pret_fcfa": 250000, "duree_mois": 12, "prets_anterieurs": 3, "groupe_solidaire": "Oui"}' http://127.0.0.1:8010/predire > /dev/null; servie=$(curl -s http://127.0.0.1:8010/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); tail -n 1 journal/predictions.jsonl | python3 -c "import json, sys; l = json.load(sys.stdin); print(l['entree']['age'], l['entree']['ville'], l['decision'] in ('accord', 'refus'), l['version'] == $servie)"
    expect:
      equals: "57 Man True True"
  - name: "Le journal t'appartient (l'API écrit sous ton UID)"
    run: |-
      [ "$(stat -c %u journal/predictions.jsonl)" = "$(id -u)" ] && echo "à toi" || echo "propriétaire : $(stat -c %U journal/predictions.jsonl)"
    expect:
      equals: "à toi"
  - name: "POST /recharger relit l'alias champion, sans redémarrer l'API"
    run: |-
      avant=$(docker inspect -f '{{.State.StartedAt}}' "$(docker compose ps -q api)"); v=$(curl -s -X POST http://127.0.0.1:8010/recharger | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); champion=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); apres=$(docker inspect -f '{{.State.StartedAt}}' "$(docker compose ps -q api)"); [ "$v" = "$champion" ] && [ "$avant" = "$apres" ] && echo "rechargé à chaud" || echo "v$v servie, champion v$champion"
    expect:
      equals: "rechargé à chaud"
hints:
  - "journal/predictions.jsonl absent : le dossier journal/ doit exister avant docker compose up, et être monté sur /journal."
  - "Le journal appartient à root : le service api n'a pas de ligne user (ou .env n'a pas ton UID). Corrige, supprime le fichier, puis docker compose up -d."
---

Envoie quelques demandes, puis regarde ce que l'API a noté :

```bash
cd ~/kori
python3 envoyer_lot.py donnees/lot_normal.csv
wc -l journal/predictions.jsonl
tail -n 2 journal/predictions.jsonl
```

400 demandes, 400 lignes : le numéro du prêt, l'entrée, la probabilité, la décision, et la version du modèle qui l'a prise.

Change maintenant de champion **sans toucher à l'API**. Pose l'alias sur l'autre version (remplace `N` par le numéro du modèle qui n'est **pas** champion), demande à l'API de recharger, puis remets le champion d'origine :

```bash
docker compose run --rm -T entrainement python -c "
import mlflow
mlflow.MlflowClient().set_registered_model_alias('risque-credit', 'champion', 'N')
"
curl -s -X POST http://127.0.0.1:8010/recharger; echo        # la version change
```

```bash
# de retour au meilleur modèle : remplace M par son numéro
docker compose run --rm -T entrainement python -c "
import mlflow
mlflow.MlflowClient().set_registered_model_alias('risque-credit', 'champion', 'M')
"
curl -s -X POST http://127.0.0.1:8010/recharger; echo
```

Aucune image reconstruite, aucun conteneur redémarré : changer de modèle en production, c'est déplacer un alias. Le chapitre 4 rendra ce déplacement automatique, et sûr.
