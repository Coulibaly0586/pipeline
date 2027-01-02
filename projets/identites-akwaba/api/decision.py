"""Le point de décision : nginx lui demande, pour chaque requête, s'il faut la laisser passer.

Il réunit qui (le jeton), depuis quoi (le certificat du poste) et pour quoi faire, puis appelle ton acces_zt.py.
"""
import csv
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from commun import charger, identite, resume


def poste(entetes):
    """Le poste prouvé par son certificat et connu de l'inventaire, ou None."""
    if entetes.get("X-Poste-Verifie") != "SUCCESS":
        return None
    nom = entetes.get("X-Poste-Nom", "").removeprefix("CN=")
    with open("/travail/donnees/postes.csv", encoding="utf-8") as f:
        return next((p for p in csv.DictReader(f) if p["poste"] == nom), None)


class Decision(BaseHTTPRequestHandler):
    def do_GET(self):
        contenu, machine = identite(self.headers), poste(self.headers)
        methode, chemin = self.headers.get("X-Methode", ""), self.headers.get("X-Chemin", "")
        if contenu is None:
            code, raison = 401, "jeton absent ou invalide"
        else:
            try:
                accord, raison = charger("acces_zt").decider(resume(contenu), machine, methode, chemin)
            except Exception as e:
                accord, raison = False, f"erreur dans acces_zt.py : {type(e).__name__}: {e}"
            code = 204 if accord is True else 403
        print(json.dumps({"qui": contenu and contenu["preferred_username"], "poste": machine and machine["poste"], "demande": f"{methode} {chemin}",
                          "decision": code, "raison": raison}, ensure_ascii=False))
        self.send_response(code)
        self.end_headers()

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("", 8001), Decision).serve_forever()
