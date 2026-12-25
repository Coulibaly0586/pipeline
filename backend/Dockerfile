# syntax=docker/dockerfile:1
# ===============================================================
#  API FastAPI - build multi-stage (cf. cours Docker, chapitre 13)
#  Contexte de build : la RACINE du dépôt (pour embarquer courses/)
#    docker build -f backend/Dockerfile -t pipeline-backend .
# ===============================================================

# ---------- Étape 1 : builder - dépendances dans un venv --------
FROM python:3.12-slim AS builder
ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv /opt/venv
# requirements d'abord => layer en cache tant qu'ils ne changent pas
COPY backend/requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/pip install -r /tmp/requirements.txt

# ---------- Étape 2 : runtime - image minimale, non-root --------
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    COURSES_DIR=/app/courses

RUN groupadd --gid 1001 app \
 && useradd --uid 1001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY backend/app ./app
COPY backend/alembic.ini ./alembic.ini
COPY backend/migrations ./migrations
COPY courses ./courses
COPY cli/pipeline.py ./cli/pipeline.py

USER app
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
