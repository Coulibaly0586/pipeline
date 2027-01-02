"""API de scoring de Kori, version Kubernetes : sert le modèle que l'init container a déposé dans /modele.

    GET  /sante     le processus répond (sonde de vie)
    GET  /pret      le modèle est chargé (sonde de disponibilité), et sa version
    POST /predire   une demande de prêt -> probabilité de défaut et décision
    GET  /metrics/  les métriques Prometheus
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Literal

import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram, make_asgi_app
from pydantic import BaseModel, Field

VERSION = os.environ["KORI_MODELE_VERSION"]
SEUIL_REFUS = float(os.environ.get("KORI_SEUIL_REFUS", "0.35"))

PREDICTIONS = Counter("kori_predictions_total", "Prédictions servies, par décision", ["decision"])
LATENCE = Histogram("kori_prediction_secondes", "Durée d'une prédiction")


class Demande(BaseModel):
    age: int = Field(ge=18, le=75)
    ville: str = Field(min_length=1, max_length=40)
    secteur_activite: Literal["Commerce", "Agriculture", "Artisanat", "Transport", "Restauration", "Élevage"]
    revenu_mensuel_fcfa: int = Field(gt=0)
    montant_pret_fcfa: int = Field(gt=0, le=5_000_000)
    duree_mois: int = Field(ge=1, le=60)
    prets_anterieurs: int = Field(ge=0, le=50)
    groupe_solidaire: Literal["Oui", "Non"]


etat: dict = {}


@asynccontextmanager
async def demarrage(_app: FastAPI):
    etat["modele"] = mlflow.sklearn.load_model("/modele")
    yield


app = FastAPI(title="Kori - risque de crédit", lifespan=demarrage)
app.mount("/metrics", make_asgi_app())


@app.get("/sante")
def sante() -> dict:
    return {"statut": "ok"}


@app.get("/pret")
def pret() -> dict:
    if "modele" not in etat:
        raise HTTPException(503, "modèle pas encore chargé")
    return {"statut": "pret", "version": int(VERSION), "pod": os.environ.get("HOSTNAME", "")}


@app.post("/predire")
def predire(demande: Demande) -> dict:
    with LATENCE.time():
        probabilite = float(etat["modele"].predict_proba(pd.DataFrame([demande.model_dump()]))[0, 1])
    decision = "refus" if probabilite >= SEUIL_REFUS else "accord"
    PREDICTIONS.labels(decision).inc()
    return {"probabilite_defaut": round(probabilite, 4), "decision": decision, "version": int(VERSION)}
