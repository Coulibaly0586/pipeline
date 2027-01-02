"""Le site de rendez-vous de la Clinique Akwaba (entreprise fictive), VOLONTAIREMENT mal configuré.

À n'utiliser que dans le labo du cours, sur 127.0.0.1. La configuration est relue à chaque demande :
une correction dans config.json s'applique donc tout de suite.
"""

import base64
import hashlib
import hmac
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

CONFIG, DONNEES = Path("/config/config.json"), Path("/donnees")
BLOCAGE_SECONDES = 60
echecs: dict[str, list[float]] = {}  # compte -> heures des derniers échecs


def config() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def mot_de_passe_valide(c: dict, propose: str) -> bool:
    if empreinte := c.get("mot_de_passe_hash"):
        _, sel, attendu = empreinte.split("$")
        calcule = hashlib.scrypt(propose.encode(), salt=bytes.fromhex(sel), n=2**14, r=8, p=1).hex()
        return hmac.compare_digest(calcule, attendu)
    return hmac.compare_digest(propose.encode(), c["mot_de_passe"].encode())


def connexion(c: dict, compte: str, propose: str) -> int:
    """200 si le compte et le mot de passe sont bons, 401 sinon, 429 si le compte est bloqué."""
    maximum, maintenant = c.get("essais_max", 0), time.time()
    recents = [t for t in echecs.get(compte, []) if maintenant - t < BLOCAGE_SECONDES]
    if maximum and len(recents) >= maximum:
        return 429
    if compte == c["compte"] and mot_de_passe_valide(c, propose):
        echecs.pop(compte, None)
        return 200
    if len(echecs) > 1000:
        echecs.clear()
    echecs[compte] = recents + [maintenant]
    return 401


class Site(BaseHTTPRequestHandler):
    server_version, sys_version = "Akwaba/1.0", ""

    def repondre(self, code: int, corps, genre="application/json; charset=utf-8"):
        donnees = corps if isinstance(corps, bytes) else (json.dumps(corps, ensure_ascii=False) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", genre)
        self.send_header("Content-Length", str(len(donnees)))
        if config().get("entetes_securite"):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Security-Policy", "default-src 'self'")
        if code == 401:
            self.send_header("WWW-Authenticate", 'Basic realm="Clinique Akwaba"')
        self.end_headers()
        self.wfile.write(donnees)

    def identifiants(self) -> tuple[str, str]:
        try:
            compte, _, secret = base64.b64decode(self.headers.get("Authorization", "")[6:]).decode().partition(":")
            return compte, secret
        except ValueError:
            return "", ""

    def do_GET(self):
        c, chemin = config(), urlsplit(self.path).path
        if chemin == "/":
            self.repondre(200, "<h1>Clinique Akwaba</h1><p>Prise de rendez-vous en ligne</p>\n".encode(), "text/html; charset=utf-8")
        elif chemin == "/sante":
            self.repondre(200, {"etat": "ok"})
        elif chemin == "/rendezvous":
            try:
                agenda = json.loads((DONNEES / "rendezvous.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return self.repondre(503, {"erreur": "agenda indisponible"})
            self.repondre(200, {"rendezvous": len(agenda), "prochain": agenda[0]["heure"]})
        elif chemin == "/export/patients.csv":
            code = 200 if c.get("export_public") else connexion(c, *self.identifiants())
            if code != 200:
                return self.repondre(code, {"erreur": "trop d'essais" if code == 429 else "connexion requise"})
            self.repondre(200, (DONNEES / "patients.csv").read_bytes(), "text/csv; charset=utf-8")
        elif chemin == "/debug" and c.get("debug"):
            self.repondre(200, {"configuration": c})
        else:
            self.repondre(404, {"erreur": "page inconnue"})

    def do_POST(self):
        if urlsplit(self.path).path != "/connexion":
            return self.repondre(404, {"erreur": "page inconnue"})
        corps = self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 4096)).decode(errors="replace")
        champs = {cle: v[0] for cle, v in parse_qs(corps).items()}
        code = connexion(config(), champs.get("compte", ""), champs.get("mot_de_passe", ""))
        self.repondre(code, {200: {"connexion": "acceptée"}, 401: {"connexion": "refusée"}, 429: {"connexion": "bloquée, trop d'essais"}}[code])


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Site).serve_forever()
