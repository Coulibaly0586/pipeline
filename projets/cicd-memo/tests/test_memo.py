"""Tests de Mémo : bibliothèque standard uniquement (python -m unittest)."""

import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

# Données dans un dossier temporaire, AVANT d'importer Mémo (il lit l'environnement à l'import)
os.environ["MEMO_DATA_DIR"] = tempfile.mkdtemp(prefix="memo-tests-")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import memo  # noqa: E402


class MemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), memo.Handler)  # port libre choisi par le système
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, path: str, body: bytes | None = None) -> tuple[int, object]:
        req = urllib.request.Request(self.url + path, data=body, method="POST" if body is not None else "GET")
        try:
            with urllib.request.urlopen(req) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read())

    def test_sante(self) -> None:
        status, body = self.request("/sante")
        self.assertEqual(status, 200)
        self.assertEqual(body["statut"], "ok")

    def test_ajouter_puis_lire_une_note(self) -> None:
        status, note = self.request("/notes", json.dumps({"texte": "Écrire les tests"}).encode())
        self.assertEqual(status, 201)
        self.assertEqual(note["texte"], "Écrire les tests")
        _, notes = self.request("/notes")
        self.assertIn("Écrire les tests", [n["texte"] for n in notes])

    def test_corps_invalide(self) -> None:
        status, body = self.request("/notes", b"pas du json")
        self.assertEqual(status, 400)
        self.assertIn("erreur", body)

    def test_page_inconnue(self) -> None:
        status, _ = self.request("/inconnue")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
