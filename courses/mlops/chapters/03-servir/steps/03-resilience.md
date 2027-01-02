---
title: Quand MLflow tombe
points: 30
checks:
  - name: "La copie locale du champion est dans cache/, et c'est bien la version champion"
    run: |-
      champion=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); [ "$(cat cache/champion 2> /dev/null)" = "$champion" ] && [ -d "cache/v$champion" ] && echo "copie de v$champion" || echo "cache/champion : '$(cat cache/champion 2> /dev/null)', champion : v$champion"
    expect:
      matches: '^copie de v[0-9]+$'
  - name: "MLflow arrêté, l'API redémarre sur sa copie locale et refuse de recharger (503) ; MLflow revenu, elle recharge depuis le registre"
    run: |-
      sante() { curl -sf http://127.0.0.1:8010/sante | python3 -c "import json, sys; d = json.load(sys.stdin); print(d['version'], d['source'])"; }
      attendre() { for _ in $(seq 40); do r=$(sante 2> /dev/null) && [ -n "$r" ] && { echo "$r"; return; }; sleep 1; done; echo "l'API ne répond pas"; }
      docker compose stop mlflow > /dev/null 2>&1
      docker compose restart api > /dev/null 2>&1
      pendant=$(attendre)
      code=$(curl -s -w '\n%{http_code}' -X POST http://127.0.0.1:8010/recharger | tail -n 1)
      docker compose up -d --wait mlflow > /dev/null 2>&1
      apres=$(curl -sf -X POST http://127.0.0.1:8010/recharger | python3 -c "import json, sys; d = json.load(sys.stdin); print(d['version'], d['source'])")
      echo "$pendant | $code | $apres"
    expect:
      matches: '^([0-9]+) copie locale \| 503 \| \1 registre$'
hints:
  - "L'API ne redémarre pas sans MLflow : le démarrage doit attraper l'erreur de charger(), puis appeler charger_copie()."
  - "L'API met plus d'une minute à démarrer sans MLflow : MLFLOW_HTTP_REQUEST_MAX_RETRIES et MLFLOW_HTTP_REQUEST_TIMEOUT limitent les tentatives (service api de compose.yaml)."
  - "cache/ vide : le dossier doit exister avant docker compose up, et être monté sur /cache."
---

L'API charge le champion depuis MLflow. Et si MLflow est en panne au moment où l'API redémarre, par exemple après une mise à jour du serveur ? Sans précaution, l'API ne démarre plus du tout : une panne du **registre** devient une panne de la **production**.

Le code de l'étape 1 s'en protège déjà :

- chaque champion chargé est copié dans `cache/` (une copie par version, et le numéro du champion dans `cache/champion`) ;
- au démarrage, si MLflow ne répond pas, l'API repart sur cette copie, et `/sante` le dit (`"source": "copie locale"`) ;
- `/recharger` répond **503** si MLflow est injoignable, et garde le modèle en cours.

Vérifie-le, en coupant MLflow pour de bon :

```bash
cd ~/kori
ls cache/
docker compose stop mlflow
docker compose restart api
sleep 5
curl -s http://127.0.0.1:8010/sante; echo                    # "source": "copie locale"
curl -s -X POST http://127.0.0.1:8010/recharger; echo        # 503 : le modèle en cours reste servi
docker compose up -d --wait mlflow
curl -s -X POST http://127.0.0.1:8010/recharger; echo        # "source": "registre"
```

Les agences n'ont rien vu : les demandes de prêt ont continué d'être notées, par le même modèle.

> Une autre façon de faire : copier le modèle **dans l'image** de l'API au moment du déploiement. L'API ne dépend plus du tout du registre, mais changer de champion demande alors une nouvelle image. Ici, on garde l'alias pour changer de modèle en une seconde, et la copie locale pour survivre à une panne.
