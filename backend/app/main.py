from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.content.loader import get_catalog
from app.search import get_index
from app.routers import auth, cli, courses, discover, exams, health, progress, quiz


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Échouer au démarrage si un cours est invalide (fail fast),
    # plutôt qu'au premier élève qui ouvre la page.
    # Le schéma de la base est géré par Alembic (service « migrate »), pas ici.
    get_catalog()
    get_index()  # index de recherche construit au démarrage, pas à la 1re requête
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

app.include_router(health.router)
app.include_router(courses.router)
app.include_router(quiz.router)
app.include_router(exams.router)
app.include_router(auth.router)
app.include_router(progress.router)
app.include_router(cli.router)
app.include_router(discover.router)
