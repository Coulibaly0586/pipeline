## La démarche

Le service applique le modèle **et** le seuil, chargés ensemble ; il refuse les entrées absurdes, journalise chaque décision, ne tourne pas en root. Puis la surveillance : des métriques, une cible Prometheus, une alerte sur le taux de blocage.

## L'API

`api/requirements.txt` :

```text
fastapi==0.170.9
uvicorn==0.58.0
mlflow-skinny==3.19.0
scikit-learn==1.10.0
pandas==3.1.2
skops==0.16.0
prometheus-client==0.27.0
```

`api/Dockerfile` :

```dockerfile
# L'API de scoring : les mêmes versions de scikit-learn, pandas et skops que l'entraînement
FROM python:3.12-slim
ENV HOME=/tmp PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 GIT_PYTHON_REFRESH=quiet
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY service.py .
EXPOSE 8000
CMD ["uvicorn", "service:app", "--host", "0.0.0.0", "--port", "8000"]
```

`api/service.py` :

```python
"""API de scoring de Sika : note chaque transaction avec le champion du registre, et décide.

    GET  /sante       le modèle servi, sa version et le seuil de blocage
    POST /score       une transaction -> score de fraude et décision (bloquer / laisser)
    POST /recharger   recharge le champion et le seuil (après une promotion)
    GET  /metrics     les métriques Prometheus
"""

from __future__ import annotations

import json
import os
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Gauge, Histogram, make_asgi_app
from pydantic import BaseModel, Field

NOM_MODELE = "detection-fraude"
DECISION = Path(os.environ.get("SIKA_DECISION", "/config/decision.yaml"))
JOURNAL = Path(os.environ.get("SIKA_JOURNAL", "/journal/decisions.jsonl"))

DECISIONS = Counter("sika_decisions_total", "Transactions notées, par décision", ["decision"])
SCORES = Histogram("sika_score", "Score de fraude des transactions notées",
                   buckets=[0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0])
LATENCE = Histogram("sika_score_secondes", "Durée d'une notation")
VERSION = Gauge("sika_modele_version", "Version du modèle servi")
SEUIL = Gauge("sika_seuil", "Seuil de blocage appliqué")


class Transaction(BaseModel):
    id_transaction: str = Field(min_length=1, max_length=20)
    heure: int = Field(ge=0, le=23)
    type_transaction: Literal["transfert", "paiement", "retrait", "depot"]
    canal: Literal["ussd", "application"]
    ville: str = Field(min_length=1, max_length=40)
    montant_fcfa: int = Field(gt=0, le=2_000_000)
    anciennete_compte_jours: int = Field(ge=1)
    transactions_24h: int = Field(ge=0, le=500)
    nouveau_beneficiaire: Literal["Oui", "Non"]
    ratio_montant_habituel: float = Field(gt=0)


etat: dict = {}


def charger() -> None:
    """Le champion du registre (l'alias, jamais un numéro écrit en dur), et le seuil choisi sur le coût."""
    version = mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, "champion").version
    modele = mlflow.sklearn.load_model(f"models:/{NOM_MODELE}/{version}")
    seuil = float(yaml.safe_load(DECISION.read_text(encoding="utf-8"))["seuil"])
    etat.update(modele=modele, version=int(version), seuil=seuil)
    VERSION.set(int(version))
    SEUIL.set(seuil)


@asynccontextmanager
async def demarrage(_app: FastAPI):
    charger()
    yield


app = FastAPI(title="Sika - détection de fraude", lifespan=demarrage)
app.mount("/metrics", make_asgi_app())


@app.get("/sante")
def sante() -> dict:
    return {"statut": "ok", "modele": NOM_MODELE, "version": etat["version"], "seuil": etat["seuil"]}


@app.post("/score")
def score(transaction: Transaction) -> dict:
    debut = time.perf_counter()
    entree = transaction.model_dump(exclude={"id_transaction"})
    probabilite = float(etat["modele"].predict_proba(pd.DataFrame([entree]))[0, 1])
    decision = "bloquer" if probabilite >= etat["seuil"] else "laisser"
    DECISIONS.labels(decision).inc()
    SCORES.observe(probabilite)
    LATENCE.observe(time.perf_counter() - debut)
    reponse = {"id_transaction": transaction.id_transaction, "score": round(probabilite, 4),
               "decision": decision, "version": etat["version"]}
    ligne = {"horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"), "entree": entree, **reponse}
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return reponse


@app.post("/recharger")
def recharger() -> dict:
    try:
        charger()
    except Exception as erreur:   # le modèle en cours reste servi
        raise HTTPException(503, f"rechargement impossible, la version {etat['version']} reste servie : {erreur}")
    return sante()
```

Les services ajoutés à `compose.yaml` :

```yaml
  api:
    build: ./api
    image: sika-api
    user: "${UID:?UID manquant dans .env}:${GID:?GID manquant dans .env}"
    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
    volumes:
      - ./decision.yaml:/config/decision.yaml:ro
      - ./journal:/journal
    ports:
      - "127.0.0.1:8020:8000"
    depends_on:
      mlflow:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/sante')"]
      interval: 5s
      start_period: 30s
      retries: 12

  prometheus:
    image: prom/prometheus:v3.17.0
    volumes:
      - ./observabilite:/etc/prometheus:ro
    ports:
      - "127.0.0.1:9097:9090"
    depends_on:
      - api

```

## La surveillance

`observabilite/prometheus.yml` :

```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s

rule_files:
  - alertes.yml

scrape_configs:
  - job_name: sika-api
    metrics_path: /metrics/
    static_configs:
      - targets: ["api:8000"]
```

`observabilite/alertes.yml` :

```yaml
groups:
  - name: sika
    rules:
      # La part de transactions bloquées sur 10 minutes : elle double pendant une attaque, ou si le modèle déraille
      - alert: TauxDeBlocageAnormal
        expr: >-
          sum(rate(sika_decisions_total{decision="bloquer"}[10m]))
          / sum(rate(sika_decisions_total[10m])) > 0.05
        for: 1m
        labels:
          severite: page
        annotations:
          resume: "Plus de 5 % des transactions bloquées : attaque en cours, ou modèle qui déraille"
```

```bash
cd ~/sika
mkdir -p journal
docker compose up -d --build --wait
curl -s http://127.0.0.1:8020/sante
# {"statut":"ok","modele":"detection-fraude","version":1,"seuil":0.13}
python3 outils/envoyer_lot.py donnees/lot_jour.csv
# 3000 transactions envoyées, 0 en erreur, taux de blocage 1.6 %
git add -A && git commit -m "Service de scoring et surveillance"
```

Le taux de blocage en production (1,6 %) est proche de celui que `choisir_seuil.py` annonçait (1,5 %) : même modèle, même seuil, données du même mois.

## Les erreurs fréquentes

- **Le seuil écrit en dur dans le code.** Il change à chaque champion : il vient de `decision.yaml`, rechargé avec le modèle.
- **Un journal sans identifiant de transaction ni version.** Impossible, ensuite, de rapprocher une décision de son issue, ou de savoir quel modèle l'a prise.
- **`decision.yaml` monté en écriture.** L'API n'a pas à le modifier : `:ro`.
- **`metrics_path: /metrics`** sans la barre finale : FastAPI répond par une redirection (307). Prometheus la suit, mais chaque collecte coûte deux requêtes : autant viser `/metrics/`.
- **Une alerte sur le nombre de blocages** plutôt que sur leur **proportion** : elle sonne à chaque pic de trafic.
