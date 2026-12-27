#!/usr/bin/env python3
"""Relais : une petite API de webhooks, corrigée (solution de référence du banc).

C'est la cible du projet final du cours DevSecOps : à toi de trouver ses failles
avec les outils du cours, puis de les corriger. Ne la déploie jamais telle quelle.

    GET  /sante              -> {"statut": "ok"}
    POST /comptes            -> crée un compte {"nom": ..., "mot_de_passe": ...}
    GET  /jeton              -> un jeton d'accès pour un webhook
    POST /import             -> importe des webhooks (liste JSON)
"""

import hashlib
import json
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

COMPTES: dict[str, str] = {}
WEBHOOKS: list = []


def hacher(mot_de_passe: str) -> str:
    # Corrigé : PBKDF2 (lent exprès), avec un sel aléatoire gardé avec le hachage
    sel = secrets.token_bytes(16)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, 600_000)
    return sel.hex() + ":" + empreinte.hex()


def nouveau_jeton() -> str:
    # Corrigé : secrets, prévu pour produire des secrets imprévisibles
    return secrets.token_hex(16)


def importer(donnees: bytes) -> list:
    # Corrigé : JSON ne crée que des données, jamais du code
    webhooks = json.loads(donnees)
    if not isinstance(webhooks, list):
        raise ValueError("une liste de webhooks est attendue")
    return webhooks


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: object) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(payload)

    def _corps(self) -> bytes:
        return self.rfile.read(int(self.headers.get("Content-Length", 0)))

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/sante":
            self._send(200, {"statut": "ok"})
        elif self.path == "/jeton":
            self._send(200, {"jeton": nouveau_jeton()})
        else:
            self._send(404, {"erreur": "route inconnue"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path == "/comptes":
            compte = json.loads(self._corps())
            COMPTES[compte["nom"]] = hacher(compte["mot_de_passe"])
            self._send(201, {"nom": compte["nom"]})
        elif self.path == "/import":
            WEBHOOKS.extend(importer(self._corps()))
            self._send(200, {"webhooks": len(WEBHOOKS)})
        else:
            self._send(404, {"erreur": "route inconnue"})


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
