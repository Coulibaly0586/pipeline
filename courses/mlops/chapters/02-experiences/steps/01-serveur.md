---
title: Un serveur MLflow
points: 40
checks:
  - name: "MLflow répond sur 127.0.0.1:5010"
    run: |-
      curl -s http://127.0.0.1:5010/health
    expect:
      equals: "OK"
  - name: "Le port de MLflow n'est publié que sur 127.0.0.1"
    run: |-
      docker compose port mlflow 5000
    expect:
      equals: "127.0.0.1:5010"
  - name: "Les runs et les modèles de MLflow vivent dans un volume nommé, monté sur /mlflow"
    run: |-
      docker compose config --format json | python3 -c "import json, sys; v = json.load(sys.stdin)['services']['mlflow']['volumes'][0]; print(v['type'], v['target'])"
    expect:
      equals: "volume /mlflow"
  - name: "Le service entrainement tourne sous ton UID et connaît l'adresse de MLflow"
    run: |-
      vu=$(docker compose run --rm -T --no-deps entrainement sh -c 'echo "$(id -u) $MLFLOW_TRACKING_URI"'); [ "$vu" = "$(id -u) http://mlflow:5000" ] && echo conforme || echo "vu dans le conteneur : $vu"
    expect:
      equals: "conforme"
hints:
  - "« UID manquant dans .env » : refais le printf de l'étape 1 du chapitre 1, dans ~/kori."
  - "docker compose logs mlflow : une erreur de syntaxe dans la commande du serveur apparaît au démarrage."
  - "Le service entrainement a le profil outils : docker compose up ne le démarre pas, c'est voulu."
---

Écris `compose.yaml` dans `~/kori` : le serveur MLflow, et l'outil d'entraînement qu'on lance à la demande.

```yaml
services:
  mlflow:
    image: ghcr.io/mlflow/mlflow:v3.19.0
    command: >-
      mlflow server --host 0.0.0.0 --port 5000
      --backend-store-uri sqlite:////mlflow/mlflow.db
      --artifacts-destination /mlflow/artefacts
      --allowed-hosts mlflow:5000,localhost:5010,127.0.0.1:5010
    volumes:
      - mlflow:/mlflow
    ports:
      - "127.0.0.1:5010:5000"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health')"]
      interval: 5s
      retries: 20

  # L'outil d'entraînement : lancé à la demande (docker compose run), jamais par « up »
  entrainement:
    build: ./entrainement
    image: kori-entrainement
    profiles: [outils]
    user: "${UID:?UID manquant dans .env}:${GID:?GID manquant dans .env}"
    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
    volumes:
      - .:/travail
    depends_on:
      mlflow:
        condition: service_healthy

volumes:
  mlflow:
```

```bash
cd ~/kori
docker compose up -d --wait
curl -s http://127.0.0.1:5010/health; echo
```

Le service `entrainement` réutilise l'image du chapitre 1 (`image: kori-entrainement`), et monte tout le dossier dans `/travail`. À partir de maintenant, on entraîne avec :

```bash
docker compose run --rm entrainement python entrainement/entrainer.py
```

`depends_on` avec `service_healthy` attend que MLflow réponde avant de lancer l'entraînement.
