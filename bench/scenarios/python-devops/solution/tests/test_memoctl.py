"""Les tests de memoctl : aucun appel au vrai Mémo."""

import tarfile

import pytest
import requests

import memoctl


class FausseReponse:
    def __init__(self, donnees, code=200):
        self.donnees, self.status_code = donnees, code

    def json(self):
        return self.donnees

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(response=self)


@pytest.fixture
def memo(monkeypatch):
    """Un faux Mémo : chaque chemin renvoie sa réponse."""
    reponses = {"/sante": {"statut": "ok"}, "/notes": [{"texte": "a", "date": "d1"}, {"texte": "b", "date": "d2"}]}

    def fausse_requete(methode, url, **options):
        return FausseReponse(reponses[url.split("8098")[1]])

    monkeypatch.setattr(memoctl.requests, "request", fausse_requete)
    return reponses


@pytest.fixture
def panne(monkeypatch):
    def injoignable(methode, url, **options):
        raise requests.ConnectionError("connexion refusée")

    monkeypatch.setattr(memoctl.requests, "request", injoignable)
    monkeypatch.setattr(memoctl.time, "sleep", lambda secondes: None)


def test_etat(memo, capsys):
    assert memoctl.main(["--url", "http://test:8098", "etat"]) == 0
    assert capsys.readouterr().out.strip() == "Mémo : ok, 2 notes"


def test_lister_json(memo, capsys):
    assert memoctl.main(["--url", "http://test:8098", "lister", "--json"]) == 0
    assert '"texte": "b"' in capsys.readouterr().out


def test_lister_limite(memo, capsys):
    assert memoctl.main(["--url", "http://test:8098", "lister", "--limite", "1"]) == 0
    assert capsys.readouterr().out.strip() == "b"


def test_memo_injoignable(panne):
    assert memoctl.main(["--url", "http://test:8098", "etat"]) == 1


def test_configuration_sans_url(tmp_path):
    config = tmp_path / "instances.yaml"
    config.write_text("instances:\n  - nom: oubliee\n", encoding="utf-8")
    assert memoctl.main(["inventaire", "--config", str(config)]) == 2


def test_sous_commande_inconnue():
    with pytest.raises(SystemExit) as sortie:
        memoctl.main(["nimporte-quoi"])
    assert sortie.value.code == 2


def test_rotation(tmp_path):
    donnees = tmp_path / "data"
    donnees.mkdir()
    (donnees / "notes.json").write_text("[]", encoding="utf-8")
    dossier = tmp_path / "sauvegardes"
    dossier.mkdir()
    for n in range(3):
        ancienne = dossier / f"memo-ancienne-{n}.tar.gz"
        ancienne.touch()
    assert memoctl.main(["sauvegarder", "--donnees", str(donnees), "--dossier", str(dossier), "--garder", "2"]) == 0
    archives = list(dossier.glob("memo-*.tar.gz"))
    assert len(archives) == 2
    recente = max(archives, key=lambda p: p.stat().st_mtime)
    with tarfile.open(recente) as tar:
        assert any(nom.endswith("notes.json") for nom in tar.getnames())
