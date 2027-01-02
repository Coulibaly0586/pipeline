---
title: L'API de scoring
points: 50
checks:
  - name: "L'API répond sur 127.0.0.1:8010, et sert la version que pointe l'alias champion"
    run: |-
      servie=$(curl -s http://127.0.0.1:8010/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); champion=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); [ "$servie" = "$champion" ] && echo "champion servi" || echo "l'API sert v$servie, le champion est v$champion"
    expect:
      equals: "champion servi"
  - name: "Une demande valide reçoit une probabilité entre 0 et 1, et une décision"
    run: |-
      curl -s -X POST -H 'Content-Type: application/json' -d '{"age": 34, "ville": "Daloa", "secteur_activite": "Commerce", "revenu_mensuel_fcfa": 150000, "montant_pret_fcfa": 300000, "duree_mois": 12, "prets_anterieurs": 2, "groupe_solidaire": "Oui"}' http://127.0.0.1:8010/predire | python3 -c "import json, sys; r = json.load(sys.stdin); print(0 <= r['probabilite_defaut'] <= 1, r['decision'] in ('accord', 'refus'))"
    expect:
      equals: "True True"
  - name: "Une demande absurde (un emprunteur de 12 ans) est refusée avant le modèle : 422"
    run: |-
      curl -s -w '\n%{http_code}' -X POST -H 'Content-Type: application/json' -d '{"age": 12, "ville": "Daloa", "secteur_activite": "Commerce", "revenu_mensuel_fcfa": 150000, "montant_pret_fcfa": 300000, "duree_mois": 12, "prets_anterieurs": 2, "groupe_solidaire": "Oui"}' http://127.0.0.1:8010/predire | tail -n 1
    expect:
      equals: "422"
  - name: "Ta limite : une demande de 50 millions de F CFA est refusée (422), une de 5 millions acceptée"
    run: |-
      for m in 50000000 5000000; do printf '%s ' "$(curl -s -w '\n%{http_code}' -X POST -H 'Content-Type: application/json' -d "{\"age\": 40, \"ville\": \"Abidjan\", \"secteur_activite\": \"Commerce\", \"revenu_mensuel_fcfa\": 900000, \"montant_pret_fcfa\": $m, \"duree_mois\": 24, \"prets_anterieurs\": 2, \"groupe_solidaire\": \"Oui\"}" http://127.0.0.1:8010/predire | tail -n 1)"; done
    expect:
      equals: "422 200"
  - name: "L'API et l'entraînement utilisent les mêmes versions de scikit-learn, pandas et skops"
    run: |-
      for image in kori-entrainement kori-api; do docker run --rm "$image" python -c "import sklearn, pandas, skops; print(sklearn.__version__, pandas.__version__, skops.__version__)"; done | sort -u | wc -l | tr -d ' '
    expect:
      equals: "1"
  - name: "L'API ne tourne pas en root"
    run: |-
      docker compose exec -T api id -u
    expect:
      matches: '^[1-9][0-9]*$'
hints:
  - "L'API s'arrête au démarrage avec « RESOURCE_DOES_NOT_EXIST » : l'alias champion n'existe pas (chapitre 2, dernière commande)."
  - "docker compose logs api : le démarrage charge le modèle depuis MLflow, une erreur s'y lit en clair."
  - "« Permission denied » sur journal/ ou cache/ : crée les dossiers avant docker compose up (sinon Docker les crée au nom de root)."
  - "La limite du montant : Field accepte plusieurs bornes à la fois, gt=0 et le=5_000_000."
---

Écris l'API dans `~/kori/api/`. D'abord ses dépendances, `api/requirements.txt` : **les mêmes versions** que l'entraînement pour scikit-learn, pandas et skops.

```text
fastapi==0.170.9
uvicorn==0.58.0
mlflow-skinny==3.19.0
scikit-learn==1.10.0
pandas==3.1.2
skops==0.16.0
```

`api/Dockerfile` : le code est cette fois **dans** l'image, c'est elle qu'on déploie.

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

Et `api/service.py` :

```python
"""API de scoring de Kori Microfinance : sert le modèle « champion » du registre MLflow.

    GET  /sante       le modèle servi, sa version, et d'où il vient (registre ou copie locale)
    POST /predire     une demande de prêt -> probabilité de défaut et décision
    POST /recharger   recharge le champion (après une promotion ou un retour arrière)
"""

from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

NOM_MODELE = "risque-credit"
SEUIL_REFUS = float(os.environ.get("KORI_SEUIL_REFUS", "0.35"))
JOURNAL = Path(os.environ.get("KORI_JOURNAL", "/journal/predictions.jsonl"))
# La copie locale du champion : si MLflow est injoignable au démarrage, l'API repart dessus
CACHE = Path(os.environ.get("KORI_CACHE", "/cache"))

class Demande(BaseModel):
    age: int = Field(ge=18, le=75)
    ville: str = Field(min_length=1, max_length=40)
    secteur_activite: Literal["Commerce", "Agriculture", "Artisanat", "Transport", "Restauration", "Élevage"]
    revenu_mensuel_fcfa: int = Field(gt=0)
    montant_pret_fcfa: int = Field(gt=0)
    duree_mois: int = Field(ge=1, le=60)
    prets_anterieurs: int = Field(ge=0, le=50)
    groupe_solidaire: Literal["Oui", "Non"]
    # Le numéro du prêt : il ne sert pas au modèle, il rapproche la décision de son issue (chapitre 5)
    id_pret: str | None = Field(default=None, max_length=20)


etat: dict = {}


def charger() -> None:
    """Charge la version que pointe l'alias « champion » : le code ne connaît pas de numéro."""
    version = mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, "champion").version
    copie = CACHE / f"v{version}"
    if not copie.is_dir():
        mlflow.artifacts.download_artifacts(f"models:/{NOM_MODELE}/{version}", dst_path=str(copie))
    etat["modele"] = mlflow.sklearn.load_model(str(copie))
    etat["version"], etat["source"] = int(version), "registre"
    (CACHE / "champion").write_text(version, encoding="utf-8")


def charger_copie() -> None:
    """MLflow est injoignable : le dernier champion chargé, depuis la copie locale."""
    version = (CACHE / "champion").read_text(encoding="utf-8").strip()
    etat["modele"] = mlflow.sklearn.load_model(str(CACHE / f"v{version}"))
    etat["version"], etat["source"] = int(version), "copie locale"


@asynccontextmanager
async def demarrage(_app: FastAPI):
    try:
        charger()
    except Exception as erreur:  # MLflow arrêté, réseau coupé : on sert le dernier champion connu
        if not (CACHE / "champion").is_file():
            raise
        print(f"MLflow injoignable ({type(erreur).__name__}) : démarrage sur la copie locale", flush=True)
        charger_copie()
    yield


app = FastAPI(title="Kori - risque de crédit", lifespan=demarrage)


@app.get("/sante")
def sante() -> dict:
    return {"statut": "ok", "modele": NOM_MODELE, "version": etat["version"], "source": etat["source"]}


@app.post("/predire")
def predire(demande: Demande) -> dict:
    entree = demande.model_dump(exclude={"id_pret"})
    probabilite = float(etat["modele"].predict_proba(pd.DataFrame([entree]))[0, 1])
    decision = "refus" if probabilite >= SEUIL_REFUS else "accord"
    reponse = {"probabilite_defaut": round(probabilite, 4), "decision": decision, "version": etat["version"]}
    # Le journal des prédictions : ce que le modèle a vu en production, pour surveiller la dérive
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                            "id_pret": demande.id_pret, "entree": entree, **reponse}, ensure_ascii=False) + "\n")
    return reponse


@app.post("/recharger")
def recharger() -> dict:
    try:
        charger()
    except Exception as erreur:   # le modèle en cours reste servi
        raise HTTPException(503, f"MLflow injoignable, le modèle v{etat['version']} reste servi : {erreur}")
    return sante()
```

Ajoute le service `api` à `compose.yaml`, sous le service `entrainement` (avant le `volumes:` final) :

```yaml
  api:
    build: ./api
    image: kori-api
    user: "${UID:?UID manquant dans .env}:${GID:?GID manquant dans .env}"
    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
      # MLflow injoignable : abandonner vite, et démarrer sur la copie locale
      MLFLOW_HTTP_REQUEST_MAX_RETRIES: "1"
      MLFLOW_HTTP_REQUEST_TIMEOUT: "5"
    volumes:
      - ./journal:/journal
      - ./cache:/cache
    ports:
      - "127.0.0.1:8010:8000"
    depends_on:
      mlflow:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/sante')"]
      interval: 5s
      start_period: 30s
      retries: 12
```

Crée les dossiers du journal et de la copie locale **avant** de démarrer (sinon Docker les crée au nom de root), puis lance l'API :

```bash
cd ~/kori
mkdir -p journal cache
docker compose up -d --build --wait
curl -s http://127.0.0.1:8010/sante; echo
curl -s -X POST -H 'Content-Type: application/json' \
  -d '{"age": 34, "ville": "Daloa", "secteur_activite": "Agriculture", "revenu_mensuel_fcfa": 90000, "montant_pret_fcfa": 300000, "duree_mois": 6, "prets_anterieurs": 0, "groupe_solidaire": "Non"}' \
  http://127.0.0.1:8010/predire; echo
```

Une mensualité de 50 000 F CFA pour 90 000 F CFA de revenu, pas d'historique, pas de groupe solidaire : le modèle juge le risque élevé. Essaie aussi une demande avec `"age": 12` : l'API la refuse avant même d'appeler le modèle.

**À toi.** Kori ne prête jamais plus de 5 000 000 F CFA. Une demande à 50 millions est une faute de saisie (deux zéros de trop), et le modèle la noterait quand même. Ajoute cette limite dans `Demande`, reconstruis l'API (`docker compose up -d --build --wait`), et vérifie qu'une telle demande reçoit un 422.

> La documentation interactive de l'API est sur http://127.0.0.1:8010/docs (par le tunnel SSH, comme MLflow).
