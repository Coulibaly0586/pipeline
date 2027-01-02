"""Échange de dossiers entre la Clinique Akwaba et le laboratoire Lagune.

    ./labo python echange.py envoyer  CLAIR COLIS NUMERO     (chez Akwaba)
    ./labo python echange.py recevoir COLIS CLAIR            (chez Lagune)

Le colis est signé par Akwaba, puis chiffré pour Lagune. Le numéro d'envoi empêche de rejouer un ancien colis.
"""
import json
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import serialization

from envelopper import fermer, ouvrir

CLES, JOURNAL = Path("cles"), Path("echange/recus.txt")
DOMAINE = b"akwaba-lagune/colis/v1\0"      # une signature faite ici ne vaut nulle part ailleurs


def publique(nom):
    return serialization.load_pem_public_key((CLES / f"{nom}.pub").read_bytes())


def privee(nom):
    return serialization.load_pem_private_key((CLES / f"{nom}.key").read_bytes(), None)


def envoyer(clair: bytes, numero: int) -> bytes:
    entete = json.dumps({"de": "akwaba", "pour": "lagune", "numero": numero}).encode()
    message = len(entete).to_bytes(4, "big") + entete + clair
    signature = privee("akwaba-signature").sign(DOMAINE + message)      # 64 octets
    return fermer(signature + message, publique("lagune"))


def recevoir(colis: bytes, dernier: int) -> tuple[bytes, int]:
    contenu = ouvrir(colis, privee("lagune"))
    signature, message = contenu[:64], contenu[64:]
    publique("akwaba-signature").verify(signature, DOMAINE + message)      # avant de lire quoi que ce soit
    taille = int.from_bytes(message[:4], "big")
    entete, clair = json.loads(message[4:4 + taille]), message[4 + taille:]
    if (entete["de"], entete["pour"]) != ("akwaba", "lagune"):
        raise ValueError("colis destiné à quelqu'un d'autre")
    if entete["numero"] <= dernier:
        raise ValueError("colis déjà reçu, ou plus ancien que le dernier")
    return clair, entete["numero"]


if __name__ == "__main__":
    action, source, cible = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    try:
        if action == "envoyer":
            cible.write_bytes(envoyer(source.read_bytes(), int(sys.argv[4])))
        else:
            dernier = int(JOURNAL.read_text().split()[-1]) if JOURNAL.exists() else 0
            clair, numero = recevoir(source.read_bytes(), dernier)
            cible.write_bytes(clair)
            JOURNAL.parent.mkdir(exist_ok=True)
            with JOURNAL.open("a") as journal:
                print(numero, file=journal)
    except (InvalidTag, InvalidSignature):
        sys.exit("REFUSÉ : colis modifié, ou qui ne vient pas d'Akwaba")
    except ValueError as erreur:
        sys.exit(f"REFUSÉ : {erreur}")
