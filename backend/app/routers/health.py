from fastapi import APIRouter, Response, status

from app.db import db_is_ready

router = APIRouter(tags=["santé"])


@router.get("/health")
def liveness() -> dict[str, str]:
    """Le processus répond (sonde liveness Kubernetes / healthcheck Docker)."""
    return {"status": "ok"}


@router.get("/health/ready")
def readiness(response: Response) -> dict[str, str]:
    """Prêt à servir : la base de données est joignable (sonde readiness)."""
    if db_is_ready():
        return {"status": "ready", "database": "ok"}
    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "not_ready", "database": "unreachable"}
