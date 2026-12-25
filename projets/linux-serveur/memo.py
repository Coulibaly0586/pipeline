#!/usr/bin/env python3
"""Mémo : une petite API de notes, le projet fil rouge du cours Linux.

Bibliothèque standard uniquement (rien à installer). Elle écoute sur
127.0.0.1 : c'est nginx (chapitre 9) qui la publiera sur le port 80.

    GET  /sante        -> {"statut": "ok", ...}
    GET  /notes        -> la liste des notes
    POST /notes        -> ajoute une note (corps : {"texte": "..."})

Variables d'environnement :
    MEMO_HOST      adresse d'écoute (défaut 127.0.0.1 ; 0.0.0.0 dans un conteneur)
    MEMO_PORT      port d'écoute (défaut 8080)
    MEMO_DATA_DIR  dossier des données (défaut ./data)
"""

import getpass
import json
import os
import signal
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = os.environ.get("MEMO_HOST", "127.0.0.1")
PORT = int(os.environ.get("MEMO_PORT", "8080"))
DATA_DIR = Path(os.environ.get("MEMO_DATA_DIR", "data"))
NOTES = DATA_DIR / "notes.json"
STARTED = datetime.now(timezone.utc)


def utilisateur() -> str:
    """L'utilisateur réel du processus (pwd sous Linux ; getpass ailleurs, par exemple sous Windows)."""
    try:
        import pwd

        return pwd.getpwuid(os.geteuid()).pw_name
    except ImportError:
        return getpass.getuser()


def log(message: str) -> None:
    # Sur la sortie standard : systemd l'envoie dans journald (chapitre 5)
    print(f"memo: {message}", flush=True)


def read_notes() -> list:
    try:
        return json.loads(NOTES.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


class Handler(BaseHTTPRequestHandler):
    server_version = "memo/1.0"

    def _send(self, status: int, body: object) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if self.command != "HEAD":  # HEAD : les en-têtes seulement (curl -I)
            self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802 (nom imposé par http.server)
        if self.path == "/sante":
            uptime = int((datetime.now(timezone.utc) - STARTED).total_seconds())
            self._send(200, {"statut": "ok", "pid": os.getpid(), "utilisateur": utilisateur(),
                             "uptime_s": uptime})
        elif self.path == "/notes":
            self._send(200, read_notes())
        else:
            self._send(404, {"erreur": "introuvable"})

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/notes":
            self._send(404, {"erreur": "introuvable"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            texte = str(json.loads(self.rfile.read(length) or b"{}")["texte"])[:500]
        except (ValueError, KeyError):
            self._send(400, {"erreur": "corps attendu : {\"texte\": \"...\"}"})
            return
        notes = read_notes()
        notes.append({"texte": texte, "date": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        NOTES.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
        self._send(201, notes[-1])

    def log_message(self, fmt: str, *args) -> None:
        log(f"{self.address_string()} {fmt % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)

    def stop(signum: int, _frame) -> None:
        # SIGTERM (kill, systemctl stop) : on termine proprement (chapitre 4)
        log(f"arrêt propre ({signal.Signals(signum).name})")
        server.shutdown()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    log(f"démarré sur {HOST}:{PORT} (pid {os.getpid()}, données : {DATA_DIR.resolve()})")
    import threading

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    thread.join()
    server.server_close()
    sys.exit(0)


if __name__ == "__main__":
    main()
