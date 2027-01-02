"""API de scoring de Kori Microfinance : sert le modèle « champion » du registre MLflow.

    GET  /sante       le modèle servi, sa version, et d'où il vient (registre ou copie locale)
    POST /predire     une demande de prêt -> probabilité de défaut et décision
    POST /recharger   recharge le champion (après une promotion ou un retour arrière)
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
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Gauge, Histogram, make_asgi_app
from pydantic import BaseModel, Field

NOM_MODELE = "risque-credit"
SEUIL_REFUS = float(os.environ.get("KORI_SEUIL_REFUS", "0.35"))
JOURNAL = Path(os.environ.get("KORI_JOURNAL", "/journal/predictions.jsonl"))
# La copie locale du champion : si MLflow est injoignable au démarrage, l'API repart dessus
CACHE = Path(os.environ.get("KORI_CACHE", "/cache"))

PREDICTIONS = Counter("kori_predictions_total", "Prédictions servies, par décision", ["decision"])
LATENCE = Histogram("kori_prediction_secondes", "Durée d'une prédiction")
VERSION = Gauge("kori_modele_version", "Version du modèle servi")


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


def charger() -> None:
    """Charge la version que pointe l'alias « champion » : le code ne connaît pas de numéro."""
    version = mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, "champion").version
    copie = CACHE / f"v{version}"
    if not copie.is_dir():
        mlflow.artifacts.download_artifacts(f"models:/{NOM_MODELE}/{version}", dst_path=str(copie))
    etat["modele"] = mlflow.sklearn.load_model(str(copie))
    etat["version"], etat["source"] = int(version), "registre"
    (CACHE / "champion").write_text(version, encoding="utf-8")
    VERSION.set(int(version))


def charger_copie() -> None:
    """MLflow est injoignable : le dernier champion chargé, depuis la copie locale."""
    version = (CACHE / "champion").read_text(encoding="utf-8").strip()
    etat["modele"] = mlflow.sklearn.load_model(str(CACHE / f"v{version}"))
    etat["version"], etat["source"] = int(version), "copie locale"
    VERSION.set(int(version))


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
app.mount("/metrics", make_asgi_app())


@app.get("/sante")
def sante() -> dict:
    return {"statut": "ok", "modele": NOM_MODELE, "version": etat["version"], "source": etat["source"]}


@app.post("/predire")
def predire(demande: Demande) -> dict:
    debut = time.perf_counter()
    entree = demande.model_dump()
    probabilite = float(etat["modele"].predict_proba(pd.DataFrame([entree]))[0, 1])
    decision = "refus" if probabilite >= SEUIL_REFUS else "accord"
    PREDICTIONS.labels(decision).inc()
    LATENCE.observe(time.perf_counter() - debut)
    reponse = {"probabilite_defaut": round(probabilite, 4), "decision": decision, "version": etat["version"]}
    # Le journal des prédictions : ce que le modèle a vu en production, pour surveiller la dérive
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                            "entree": entree, **reponse}, ensure_ascii=False) + "\n")
    return reponse


@app.post("/recharger")
def recharger() -> dict:
    try:
        charger()
    except Exception as erreur:   # le modèle en cours reste servi
        raise HTTPException(503, f"MLflow injoignable, le modèle v{etat['version']} reste servi : {erreur}")
    return sante()
