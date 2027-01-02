---
title: L'API de scoring
points: 80
checks:
  - name: "L'API répond sur 127.0.0.1:8020 : elle sert le champion, avec le seuil de decision.yaml"
    run: |-
      c=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])" 2> /dev/null); s=$(sed -n 's/^seuil: *\([0-9.]*\).*/\1/p' decision.yaml); curl -s http://127.0.0.1:8020/sante | python3 -c "
      import json, sys
      d = json.load(sys.stdin)
      print('champion et seuil' if str(d.get('version')) == '$c' and abs(float(d.get('seuil', -1)) - float('$s')) < 1e-9 else d)"
    expect:
      equals: "champion et seuil"
  - name: "Une transaction très suspecte est bloquée, une transaction banale passe"
    run: |-
      n() { curl -s -X POST http://127.0.0.1:8020/score -H 'Content-Type: application/json' -d "$1" | python3 -c "import json, sys; print(json.load(sys.stdin).get('decision'))"; }
      echo "$(n '{"id_transaction": "CTRL-SUSPECTE", "heure": 3, "type_transaction": "retrait", "canal": "ussd", "ville": "Abidjan", "montant_fcfa": 900000, "anciennete_compte_jours": 5, "transactions_24h": 18, "nouveau_beneficiaire": "Non", "ratio_montant_habituel": 12.0}') $(n '{"id_transaction": "CTRL-BANALE", "heure": 14, "type_transaction": "paiement", "canal": "ussd", "ville": "Bouak\u00e9", "montant_fcfa": 3000, "anciennete_compte_jours": 900, "transactions_24h": 1, "nouveau_beneficiaire": "Non", "ratio_montant_habituel": 0.9}')"
    expect:
      equals: "bloquer laisser"
  - name: "Une entrée absurde est refusée avant le modèle : heure 25, ou canal inconnu (422)"
    run: |-
      t='{"id_transaction": "CTRL-X", "heure": 14, "type_transaction": "paiement", "canal": "ussd", "ville": "Man", "montant_fcfa": 3000, "anciennete_compte_jours": 900, "transactions_24h": 1, "nouveau_beneficiaire": "Non", "ratio_montant_habituel": 0.9}'
      a=$(curl -s -o /dev/null -w '%{http_code}' -X POST http://127.0.0.1:8020/score -H 'Content-Type: application/json' -d "${t/\"heure\": 14/\"heure\": 25}")
      b=$(curl -s -o /dev/null -w '%{http_code}' -X POST http://127.0.0.1:8020/score -H 'Content-Type: application/json' -d "${t/\"ussd\"/\"sms\"}")
      echo "$a $b"
    expect:
      equals: "422 422"
  - name: "Chaque décision est journalisée dans journal/decisions.jsonl : identifiant, score, décision, version"
    run: |-
      id="CTRL-$RANDOM$RANDOM"; curl -s -o /dev/null -X POST http://127.0.0.1:8020/score -H 'Content-Type: application/json' -d "{\"id_transaction\": \"$id\", \"heure\": 10, \"type_transaction\": \"depot\", \"canal\": \"application\", \"ville\": \"Daloa\", \"montant_fcfa\": 20000, \"anciennete_compte_jours\": 300, \"transactions_24h\": 2, \"nouveau_beneficiaire\": \"Non\", \"ratio_montant_habituel\": 1.1}"; sleep 1
      grep -F "\"$id\"" journal/decisions.jsonl | tail -n 1 | python3 -c "
      import json, sys
      l = json.loads(sys.stdin.read() or '{}')
      print('journalisée' if {'id_transaction', 'score', 'decision', 'version'} <= set(l) else f'ligne absente ou incomplète : {sorted(l)}')"
    expect:
      equals: "journalisée"
  - name: "L'API ne tourne pas en root, et utilise les mêmes scikit-learn, pandas et skops que l'entraînement"
    run: |-
      u=$(docker compose exec -T api id -u); v=$(for b in scikit-learn pandas skops; do [ "$(grep "^$b==" api/requirements.txt)" = "$(grep "^$b==" entrainement/requirements.txt)" ] && [ -n "$(grep "^$b==" api/requirements.txt)" ] && echo ok; done | wc -l); echo "uid $([ "$u" != 0 ] && echo 'non root' || echo root) | $v/3 identiques"
    expect:
      equals: "uid non root | 3/3 identiques"
hints:
  - "La décision : « bloquer » si le score est supérieur ou égal au seuil, « laisser » sinon. Le seuil vient de decision.yaml, monté dans le conteneur en lecture seule."
  - "Une validation d'entrée avec pydantic : heure: int = Field(ge=0, le=23), canal: Literal[\"ussd\", \"application\"]. FastAPI répond 422 tout seul."
  - "Le journal n'est pas écrit : le conteneur tourne avec ton UID (user: dans compose.yaml) ; le dossier journal/ doit exister sur l'hôte et t'appartenir."
  - "Le modèle se charge par l'alias : models:/detection-fraude@champion. Jamais de numéro de version dans le code."
---

Le contrat du service, tel que la plateforme de paiement l'attend :

| Route | Rôle |
|---|---|
| `GET /sante` | `{"statut": "ok", "modele": "detection-fraude", "version": 3, "seuil": 0.13}` |
| `POST /score` | une transaction (les colonnes de `lot_jour.csv`, dont `id_transaction`) → `{"id_transaction": …, "score": 0.0412, "decision": "laisser", "version": 3}` |
| `POST /recharger` | recharge le champion et le seuil, sans redémarrer ; si c'est impossible, l'ancien modèle reste servi (503) |
| `GET /metrics` | les métriques Prometheus (étape suivante) |

Et ce qui l'entoure :

- un dossier `api/` : `service.py` (FastAPI), `requirements.txt` (mêmes versions de scikit-learn, pandas et skops que l'entraînement, plus FastAPI, uvicorn et `prometheus-client==0.27.0`), un `Dockerfile` où le code est **dans** l'image ;
- un service `api` dans `compose.yaml` : publié sur `127.0.0.1:8020`, avec ton UID, `decision.yaml` monté en **lecture seule**, le dossier `journal/` monté pour écrire `journal/decisions.jsonl`, un `healthcheck` sur `/sante`, et un démarrage après MLflow (`depends_on` avec `condition: service_healthy`) ;
- chaque décision ajoutée au journal, une ligne JSON : l'horodatage, l'entrée, et la réponse.

Démarre, puis envoie une journée ordinaire, comme le ferait la plateforme :

```bash
cd ~/sika
docker compose up -d --build --wait
curl -s http://127.0.0.1:8020/sante
python3 outils/envoyer_lot.py donnees/lot_jour.csv
```

Le taux de blocage affiché doit être proche de celui que `choisir_seuil.py` a annoncé : c'est le même modèle, le même seuil, des données du même mois.

> La colonne `fraude` n'est pas dans les lots : c'est normal, la plateforme ne la connaît pas au moment de la transaction. Tu la recevras plus tard, dans les fichiers `issues_…`.
