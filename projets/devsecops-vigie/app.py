#!/usr/bin/env python3
"""Vigie : une petite API de surveillance de sites, VOLONTAIREMENT vulnérable.

C'est la cible du cours DevSecOps : chaque chapitre trouve une catégorie de
failles avec un outil automatique, puis la corrige. Ne la déploie jamais telle
quelle.

    GET  /sante                 -> {"statut": "ok"}
    GET  /sites?nom=...         -> recherche un site surveillé
    GET  /diagnostic?hote=...   -> ping d'un hôte
    POST /import                -> importe une liste de sites (YAML)
"""

import json
import sqlite3
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import yaml

DB = sqlite3.connect(":memory:", check_same_thread=False)
DB.execute("CREATE TABLE sites (nom TEXT, url TEXT)")
DB.executemany("INSERT INTO sites VALUES (?, ?)", [("pipeline", "https://example.org"), ("nourri", "https://example.com")])


def chercher_site(nom: str) -> list:
    # FAILLE (chapitre 4) : injection SQL, la saisie est collée dans la requête
    requete = f"SELECT nom, url FROM sites WHERE nom = '{nom}'"
    return DB.execute(requete).fetchall()


def diagnostiquer(hote: str) -> str:
    # FAILLE (chapitre 4) : injection de commande, le shell interprète la saisie
    resultat = subprocess.run(f"ping -c 1 {hote}", shell=True, capture_output=True, text=True)
    return resultat.stdout


def importer(contenu: str) -> list:
    # FAILLE (chapitre 4) : yaml.load sans chargeur sûr peut exécuter du code
    return yaml.load(contenu, Loader=yaml.Loader)


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: object) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802
        url = urlparse(self.path)
        params = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/sante":
            self._send(200, {"statut": "ok"})
        elif url.path == "/sites":
            self._send(200, chercher_site(params.get("nom", "")))
        elif url.path == "/diagnostic":
            self._send(200, {"sortie": diagnostiquer(params.get("hote", "localhost"))})
        else:
            self._send(404, {"erreur": "introuvable"})

    def do_POST(self) -> None:  # noqa: N802
        if urlparse(self.path).path != "/import":
            self._send(404, {"erreur": "introuvable"})
            return
        longueur = int(self.headers.get("Content-Length", "0"))
        self._send(200, {"importes": importer(self.rfile.read(longueur).decode())})


if __name__ == "__main__":
    print("vigie: démarrée sur 0.0.0.0:8000", flush=True)
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
