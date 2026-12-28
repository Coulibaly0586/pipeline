import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.content.loader import get_catalog
from app.content_editor import content_snapshot
from app.observability import ObservabilityMiddleware, metrics_response, setup_logging
from app.search import get_index
from app.routers import (
    admin,
    admin_content,
    analytics,
    auth,
    blog,
    certificates,
    cli,
    courses,
    discover,
    exams,
    health,
    news,
    profiles,
    progress,
    quiz,
)


setup_logging(get_settings().log_format)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Échouer au démarrage si un cours est invalide (fail fast),
    # plutôt qu'au premier élève qui ouvre la page.
    # Le schéma de la base est géré par Alembic (service « migrate »), pas ici.
    get_catalog()
    get_index()  # index de recherche construit au démarrage, pas à la 1re requête
    # Copie locale des cours pour l'éditeur du backoffice, préparée sans retarder le démarrage
    threading.Thread(target=content_snapshot, name="copie-des-cours", daemon=True).start()
    yield


app = FastAPI(
    title="Pipeline API",
    description="Plateforme d'apprentissage DevOps : 10 % théorie, 90 % pratique.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["*"],
)

# Mesure et journalise chaque requête (le plus à l'extérieur : il voit aussi les erreurs)
app.add_middleware(ObservabilityMiddleware)


@app.get("/metrics", include_in_schema=False)
def metrics():
    """Métriques Prometheus. Jamais exposé sur Internet : réseau interne uniquement."""
    return metrics_response()


app.include_router(health.router)
app.include_router(admin.router)
app.include_router(admin_content.router)
app.include_router(analytics.router)
app.include_router(courses.router)
app.include_router(quiz.router)
app.include_router(exams.router)
app.include_router(auth.router)
app.include_router(progress.router)
app.include_router(cli.router)
app.include_router(discover.router)
app.include_router(news.router)
app.include_router(certificates.router)
app.include_router(profiles.router)
app.include_router(blog.router)
