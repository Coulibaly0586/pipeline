"""memoctl : l'outil d'exploitation de Mémo."""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
import yaml

log = logging.getLogger("memoctl")

ESSAIS = 3
ATTENTE = 0.5  # secondes, doublée à chaque essai
DELAI = 5  # secondes par requête


class ConfigInvalide(Exception):
    """Une configuration fausse : le code 2."""


def requete(methode: str, url: str, **options) -> requests.Response:
    """Une requête HTTP, réessayée en cas d'erreur passagère (connexion, délai)."""
    for tentative in range(1, ESSAIS + 1):
        log.debug("%s %s", methode, url)
        try:
            reponse = requests.request(methode, url, timeout=DELAI, **options)
            reponse.raise_for_status()
            return reponse
        except (requests.ConnectionError, requests.Timeout) as erreur:
            if tentative == ESSAIS:
                raise
            log.warning("tentative %d/%d échouée : %s", tentative, ESSAIS, erreur)
            time.sleep(ATTENTE * 2 ** (tentative - 1))
    raise AssertionError("inatteignable")


def etat(url: str) -> int:
    statut = requete("GET", f"{url}/sante").json()["statut"]
    notes = requete("GET", f"{url}/notes").json()
    print(f"Mémo : {statut}, {len(notes)} notes")
    return 0


def ajouter(url: str, texte: str) -> int:
    requete("POST", f"{url}/notes", json={"texte": texte})
    print("note ajoutée")
    return 0


def lister(url: str, limite: int | None, en_json: bool) -> int:
    notes = requete("GET", f"{url}/notes").json()
    if limite is not None:
        notes = notes[-limite:] if limite > 0 else []
    if en_json:
        print(json.dumps(notes, ensure_ascii=False, indent=2))
    else:
        for note in notes:
            print(note["texte"])
    return 0


def lire_instances(chemin: Path) -> list[dict]:
    try:
        config = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    except OSError as erreur:
        raise ConfigInvalide(f"{chemin} : illisible ({erreur.strerror})") from erreur
    except yaml.YAMLError as erreur:
        raise ConfigInvalide(f"{chemin} : YAML invalide") from erreur
    instances = config.get("instances") if isinstance(config, dict) else None
    if not isinstance(instances, list) or not instances:
        raise ConfigInvalide(f"{chemin} : aucune liste « instances »")
    for numero, instance in enumerate(instances, start=1):
        for cle in ("nom", "url"):
            if not isinstance(instance, dict) or not instance.get(cle):
                raise ConfigInvalide(f"{chemin} : l'instance {numero} n'a pas de {cle}")
    return instances


def inventaire(chemin: Path, en_json: bool) -> int:
    resultats = []
    for instance in lire_instances(chemin):
        try:
            notes = len(requete("GET", f"{instance['url']}/notes").json())
            statut = "ok"
        except requests.RequestException:
            notes, statut = None, "injoignable"
        resultats.append({"nom": instance["nom"], "url": instance["url"], "statut": statut, "notes": notes})
    if en_json:
        print(json.dumps(resultats, ensure_ascii=False, indent=2))
    else:
        for r in resultats:
            detail = f"{r['notes']} notes" if r["statut"] == "ok" else ""
            print(f"{r['nom']:<12} {r['statut']:<12} {detail}".rstrip())
    return 0 if all(r["statut"] == "ok" for r in resultats) else 1


def sauvegarder(donnees: Path, dossier: Path, garder: int | None) -> int:
    if not donnees.is_dir():
        log.error("données introuvables : %s", donnees)
        return 1
    dossier.mkdir(parents=True, exist_ok=True)
    archive = dossier / f"memo-{datetime.now():%Y%m%d-%H%M%S}.tar.gz"
    # Une liste d'arguments, sans shell : aucun nom ne peut injecter de commande
    subprocess.run(
        ["tar", "-czf", str(archive), "-C", str(donnees.resolve().parent), donnees.resolve().name],
        check=True,
        capture_output=True,
        text=True,
    )
    print(f"sauvegarde : {archive}")
    if garder is not None:
        archives = sorted(dossier.glob("memo-*.tar.gz"), key=lambda p: p.stat().st_mtime, reverse=True)
        for ancienne in archives[garder:]:
            ancienne.unlink()
            log.info("supprimée : %s", ancienne)
    return 0


def construire_parseur() -> argparse.ArgumentParser:
    parseur = argparse.ArgumentParser(prog="memoctl", description="L'outil d'exploitation de Mémo.")
    parseur.add_argument("--url", default=os.environ.get("MEMO_URL", "http://127.0.0.1:8098"), help="adresse de Mémo")
    parseur.add_argument("-v", "--verbeux", action="store_true", help="affiche le détail (DEBUG)")
    sous = parseur.add_subparsers(dest="commande")

    sous.add_parser("etat", help="l'état de Mémo (la commande par défaut)")
    p = sous.add_parser("ajouter", help="ajoute une note")
    p.add_argument("texte")
    p = sous.add_parser("lister", help="liste les notes")
    p.add_argument("--limite", type=int, default=None, help="seulement les N dernières")
    p.add_argument("--json", action="store_true", help="en JSON")
    p = sous.add_parser("inventaire", help="vérifie toutes les instances d'un fichier YAML")
    p.add_argument("--config", type=Path, default=Path("instances.yaml"))
    p.add_argument("--json", action="store_true", help="en JSON")
    p = sous.add_parser("sauvegarder", help="archive les données de Mémo")
    p.add_argument("--donnees", type=Path, default=Path("data"))
    p.add_argument("--dossier", type=Path, default=Path("sauvegardes"))
    p.add_argument("--garder", type=int, default=None, help="ne garder que les N archives les plus récentes")
    return parseur


def main(argv: list[str] | None = None) -> int:
    args = construire_parseur().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbeux else logging.INFO, format="%(levelname)s %(message)s", force=True)
    url = args.url.rstrip("/")
    try:
        if args.commande in (None, "etat"):
            return etat(url)
        if args.commande == "ajouter":
            return ajouter(url, args.texte)
        if args.commande == "lister":
            return lister(url, args.limite, args.json)
        if args.commande == "inventaire":
            return inventaire(args.config, args.json)
        return sauvegarder(args.donnees, args.dossier, args.garder)
    except ConfigInvalide as erreur:
        log.error("%s", erreur)
        return 2
    except requests.HTTPError as erreur:
        log.error("Mémo a répondu une erreur : %s (%s)", erreur.response.status_code, url)
        return 1
    except requests.RequestException as erreur:
        log.error("Mémo injoignable : %s (%s)", url, type(erreur).__name__)
        return 1
    except subprocess.CalledProcessError as erreur:
        log.error("la commande %s a échoué : %s", erreur.cmd[0], (erreur.stderr or "").strip())
        return 1


if __name__ == "__main__":
    sys.exit(main())
