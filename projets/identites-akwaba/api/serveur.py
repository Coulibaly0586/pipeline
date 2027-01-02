"""L'API des dossiers. Elle vérifie le jeton avec ton jeton.py, puis demande la permission à ton droits.py."""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from commun import charger, identite, resume

ROUTES = [
    ("GET", r"/dossiers/([\w-]+)", "lire-dossier"),
    ("GET", r"/dossiers/([\w-]+)/rendezvous", "lire-rendezvous"),
    ("POST", r"/dossiers/([\w-]+)/ordonnances", "prescrire"),
    ("POST", r"/dossiers/([\w-]+)/delivrance", "delivrer"),
    ("DELETE", r"/dossiers/([\w-]+)", "supprimer-dossier"),
    ("GET", r"/dossiers/([\w-]+)/export", "exporter-dossier"),      # route récente : personne n'a encore écrit sa règle
]


def reponse(action, dossier):
    if action == "lire-rendezvous":
        return {"dossier": dossier["id"], "rendezvous": dossier["rendezvous"]}
    if action in ("lire-dossier", "exporter-dossier"):
        return dossier
    return {"dossier": dossier["id"], "action": action, "note": "laboratoire : rien n'est modifié"}


class Api(BaseHTTPRequestHandler):
    def envoyer(self, code, corps):
        octets = json.dumps(corps, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(octets)))
        self.end_headers()
        self.wfile.write(octets)

    def traiter(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/sante":
            return self.envoyer(200, {"etat": "ok"})
        contenu = identite(self.headers)
        if contenu is None:
            return self.envoyer(401, {"erreur": "jeton absent ou invalide"})
        for methode, chemin, action in ROUTES:
            trouve = re.fullmatch(chemin, self.path)
            if methode == self.command and trouve:
                break
        else:
            return self.envoyer(404, {"erreur": "route inconnue"})
        with open("/travail/donnees/dossiers.json", encoding="utf-8") as f:
            dossier = {d["id"]: d for d in json.load(f)}.get(trouve[1])
        qui = resume(contenu)
        try:
            accord = dossier is not None and charger("droits").autorise(qui, action, dossier) is True
        except Exception as e:
            print(f"droits.py : {type(e).__name__}: {e}")
            accord = False                                        # une erreur dans les règles ferme la porte
        print(json.dumps({"qui": qui["compte"], "action": action, "dossier": trouve[1], "decision": "accordé" if accord else "refusé"}, ensure_ascii=False))
        self.envoyer(200, reponse(action, dossier)) if accord else self.envoyer(403, {"erreur": "accès refusé"})

    do_GET = do_POST = do_DELETE = traiter

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("", 8000), Api).serve_forever()
