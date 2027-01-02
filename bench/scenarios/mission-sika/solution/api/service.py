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
