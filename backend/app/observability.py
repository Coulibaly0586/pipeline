"""Observabilité de l'API : métriques Prometheus et logs structurés.

- /metrics : format Prometheus. L'API n'est jamais exposée sur Internet (seul
  le frontend passe par Traefik) : seul Prometheus, sur le réseau interne,
  peut le lire.
- Logs : une ligne JSON par requête (ou en texte lisible, LOG_FORMAT=text),
  avec un identifiant de requête repris de l'en-tête X-Request-ID, ou créé,
  et renvoyé dans la réponse pour relier un incident à ses logs.
"""

import json
import logging
import time
import uuid
from contextvars import ContextVar

from fastapi import Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

request_id: ContextVar[str] = ContextVar("request_id", default="-")
log = logging.getLogger("pipeline")

# ---------------------------------------------------------------- métriques techniques

HTTP_REQUESTS = Counter(
    "pipeline_http_requests_total", "Requêtes HTTP reçues par l'API", ["method", "route", "status"]
)
HTTP_DURATION = Histogram(
    "pipeline_http_request_duration_seconds",
    "Durée de traitement des requêtes HTTP",
    ["method", "route"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5),
)

# ---------------------------------------------------------------- métriques métier
# Les labels restent en nombre fini (cours, chapitres, formats) : jamais d'identifiant d'élève.

STEP_CHECKS = Counter(
    "pipeline_step_checks_total", "Étapes vérifiées par pipeline check", ["course", "chapter", "result"]
)
QUIZ_ATTEMPTS = Counter("pipeline_quiz_attempts_total", "Tentatives de quiz terminées", ["course", "chapter", "outcome"])
QUIZ_SCORE = Histogram(
    "pipeline_quiz_score_ratio", "Score des quiz soumis (part des points)", ["course"],
    buckets=(0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
)
EXAM_ATTEMPTS = Counter("pipeline_exam_attempts_total", "Examens blancs terminés", ["course", "format", "outcome"])
LOGINS = Counter("pipeline_logins_total", "Connexions réussies", ["method"])
FEEDBACK = Counter("pipeline_feedback_total", "Avis laissés sur les chapitres", ["course", "helpful"])


def metrics_response() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ---------------------------------------------------------------- logs


class JsonFormatter(logging.Formatter):
    """Une ligne JSON par événement : facile à filtrer (jq, Loki, Elasticsearch)."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S") + f".{int(record.msecs):03d}Z",
            "level": record.levelname.lower(),
            "logger": record.name,
            "msg": record.getMessage(),
            "request_id": request_id.get(),
            **getattr(record, "fields", {}),
        }
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        fields = " ".join(f"{k}={v}" for k, v in getattr(record, "fields", {}).items())
        return f"{self.formatTime(record, '%H:%M:%S')} {record.levelname:<5} [{request_id.get()}] {record.getMessage()} {fields}".rstrip()


def setup_logging(fmt: str) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter() if fmt == "json" else TextFormatter())
    handler.formatter.converter = time.gmtime  # type: ignore[union-attr]  # horodatage en UTC
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(logging.INFO)
    # Le journal d'accès d'uvicorn ferait doublon avec notre ligne par requête
    logging.getLogger("uvicorn.access").disabled = True
    # Une ligne par requête sortante (collecteur d'actualités) : trop bavard
    for name in ("httpx", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)
    for name in ("uvicorn", "uvicorn.error"):
        logging.getLogger(name).handlers[:] = []
        logging.getLogger(name).propagate = True


# ---------------------------------------------------------------- middleware


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        rid = request.headers.get("x-request-id", "")[:64] or uuid.uuid4().hex[:16]
        token = request_id.set(rid)
        start = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = rid
            return response
        finally:
            duration = time.perf_counter() - start
            # Le modèle de la route (/api/courses/{course_id}), pas l'URL réelle :
            # sinon chaque identifiant créerait une nouvelle série dans Prometheus.
            route = getattr(request.scope.get("route"), "path", "non-routee")
            if route != "/metrics":
                HTTP_REQUESTS.labels(request.method, route, str(status)).inc()
                HTTP_DURATION.labels(request.method, route).observe(duration)
                level = logging.WARNING if status >= 500 else logging.INFO
                log.log(
                    level,
                    "requête",
                    extra={
                        "fields": {
                            "method": request.method,
                            "route": route,
                            "status": status,
                            "duration_ms": round(duration * 1000, 1),
                        }
                    },
                )
            request_id.reset(token)
