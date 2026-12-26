#!/usr/bin/env python3
"""Mémo, version observable : le projet fil rouge du cours Observabilité.

La même API de notes que dans le cours Linux, plus trois choses :

  - des métriques au format Prometheus sur /metrics (compteur, histogramme, jauge),
    écrites à la main avec la bibliothèque standard, pour voir ce qu'il y a dedans ;
  - un log JSON par requête sur la sortie standard (Docker le récupère, Loki le stocke) ;
  - un mode « chaos » pour provoquer des erreurs et de la lenteur, et tester les alertes.

    GET  /sante     -> {"statut": "ok", ...}
    GET  /notes     -> la liste des notes
    POST /notes     -> ajoute une note (corps : {"texte": "..."})
    GET  /metrics   -> les métriques (format texte de Prometheus)
    GET  /chaos     -> l'état du mode chaos
    POST /chaos     -> {"taux_erreur": 0.3, "latence_ms": 800} ; {} pour revenir à la normale

Variables d'environnement : MEMO_HOST (défaut 0.0.0.0), MEMO_PORT (8080), MEMO_DATA_DIR (./data),
MEMO_VERSION (2.0.0, la version affichée).
"""

import json
import os
import random
import signal
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# La version affichée (/sante, memo_build_info) : MEMO_VERSION la fixe au déploiement (cours GitOps)
VERSION = os.environ.get("MEMO_VERSION", "2.0.0")
HOST = os.environ.get("MEMO_HOST", "0.0.0.0")
PORT = int(os.environ.get("MEMO_PORT", "8080"))
DATA_DIR = Path(os.environ.get("MEMO_DATA_DIR", "data"))
NOTES = DATA_DIR / "notes.json"
STARTED = time.time()
ROUTES = ("/sante", "/notes", "/metrics", "/chaos")
BUCKETS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)

_lock = threading.Lock()
_requests: dict[tuple[str, str, str], int] = {}       # (méthode, route, code) -> nombre
_durations: dict[str, list[float]] = {}               # route -> [compte par seau…, somme, total]
_chaos = {"taux_erreur": 0.0, "latence_ms": 0}


def log(niveau: str, message: str, **champs) -> None:
    """Une ligne JSON par événement : facile à filtrer dans Loki (| json)."""
    ligne = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "niveau": niveau, "msg": message}
    print(json.dumps({**ligne, **champs}, ensure_ascii=False), flush=True)


def observe(method: str, route: str, code: int, duration: float) -> None:
    with _lock:
        key = (method, route, str(code))
        _requests[key] = _requests.get(key, 0) + 1
        series = _durations.setdefault(route, [0] * len(BUCKETS) + [0.0, 0])
        for i, limit in enumerate(BUCKETS):
            if duration <= limit:
                series[i] += 1
        series[-2] += duration
        series[-1] += 1


def metrics() -> str:
    """Le format texte de Prometheus : # HELP, # TYPE, puis une ligne par série."""
    lines = [
        "# HELP memo_http_requests_total Requêtes HTTP reçues par Mémo.",
        "# TYPE memo_http_requests_total counter",
    ]
    with _lock:
        for (method, route, code), count in sorted(_requests.items()):
            lines.append(f'memo_http_requests_total{{method="{method}",route="{route}",code="{code}"}} {count}')
        lines += [
            "# HELP memo_http_request_duration_seconds Durée de traitement des requêtes.",
            "# TYPE memo_http_request_duration_seconds histogram",
        ]
        for route, series in sorted(_durations.items()):
            for limit, count in zip(BUCKETS, series):
                lines.append(f'memo_http_request_duration_seconds_bucket{{route="{route}",le="{limit}"}} {count}')
            lines.append(f'memo_http_request_duration_seconds_bucket{{route="{route}",le="+Inf"}} {series[-1]}')
            lines.append(f'memo_http_request_duration_seconds_sum{{route="{route}"}} {series[-2]:.6f}')
            lines.append(f'memo_http_request_duration_seconds_count{{route="{route}"}} {series[-1]}')
    lines += [
        "# HELP memo_notes Nombre de notes enregistrées.",
        "# TYPE memo_notes gauge",
        f"memo_notes {len(read_notes())}",
        "# HELP memo_build_info Version de Mémo (toujours 1).",
        "# TYPE memo_build_info gauge",
        f'memo_build_info{{version="{VERSION}"}} 1',
        "# HELP process_start_time_seconds Démarrage du processus (horodatage Unix).",
        "# TYPE process_start_time_seconds gauge",
        f"process_start_time_seconds {STARTED:.0f}",
    ]
    return "\n".join(lines) + "\n"


def read_notes() -> list:
    try:
        return json.loads(NOTES.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


class Handler(BaseHTTPRequestHandler):
    server_version = f"memo/{VERSION}"

    def _send(self, status: int, body: object, content_type: str = "application/json; charset=utf-8") -> None:
        payload = body.encode() if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
        self._status = status

    def _handle(self, method: str) -> None:
        start = time.perf_counter()
        route = self.path.split("?")[0] if self.path.split("?")[0] in ROUTES else "autre"
        self._status = 500
        try:
            if route == "/notes" and (_chaos["latence_ms"] or _chaos["taux_erreur"]):
                time.sleep(_chaos["latence_ms"] / 1000)
                if random.random() < _chaos["taux_erreur"]:
                    self._send(500, {"erreur": "panne simulée (mode chaos)"})
                    return
            getattr(self, f"_{method.lower()}")(route)
        finally:
            duration = time.perf_counter() - start
            if route != "/metrics":  # les scrapes de Prometheus ne comptent pas comme du trafic
                observe(method, route, self._status, duration)
                log("erreur" if self._status >= 500 else "info", "requête", methode=method, route=route,
                    code=self._status, duree_ms=round(duration * 1000, 1))

    def _get(self, route: str) -> None:
        if route == "/sante":
            self._send(200, {"statut": "ok", "version": VERSION, "uptime_s": int(time.time() - STARTED)})
        elif route == "/notes":
            self._send(200, read_notes())
        elif route == "/metrics":
            self._send(200, metrics(), "text/plain; version=0.0.4; charset=utf-8")
        elif route == "/chaos":
            self._send(200, _chaos)
        else:
            self._send(404, {"erreur": "introuvable"})

    def _post(self, route: str) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except ValueError:
            self._send(400, {"erreur": "JSON invalide"})
            return
        if route == "/notes":
            if "texte" not in body:
                self._send(400, {"erreur": "corps attendu : {\"texte\": \"...\"}"})
                return
            notes = read_notes()
            notes.append({"texte": str(body["texte"])[:500], "date": datetime.now(timezone.utc).isoformat(timespec="seconds")})
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            NOTES.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send(201, notes[-1])
        elif route == "/chaos":
            _chaos["taux_erreur"] = min(max(float(body.get("taux_erreur", 0)), 0.0), 1.0)
            _chaos["latence_ms"] = min(max(int(body.get("latence_ms", 0)), 0), 10_000)
            log("attention", "mode chaos", **_chaos)
            self._send(200, _chaos)
        else:
            self._send(404, {"erreur": "introuvable"})

    def do_GET(self) -> None:  # noqa: N802 (nom imposé par http.server)
        self._handle("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._handle("POST")

    def log_message(self, fmt: str, *args) -> None:
        pass  # remplacé par le log JSON de _handle


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)

    def stop(signum: int, _frame) -> None:
        log("info", "arrêt propre", signal=signal.Signals(signum).name)
        threading.Thread(target=server.shutdown).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    log("info", "démarré", hote=HOST, port=PORT, version=VERSION)
    server.serve_forever()
    server.server_close()
    sys.exit(0)


if __name__ == "__main__":
    main()
