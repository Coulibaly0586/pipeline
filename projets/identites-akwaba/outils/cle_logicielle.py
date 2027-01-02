"""Une clé d'accès (passkey) logicielle, pour comprendre ce que fait un téléphone ou une clé matérielle.

Le navigateur y ajoute l'origine, c'est-à-dire l'adresse réelle du site ouvert : la page ne peut pas la choisir.
"""
import base64
import hashlib
import json
import os
import struct

import cbor2
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec


def b64(octets: bytes) -> str:
    return base64.urlsafe_b64encode(octets).rstrip(b"=").decode()


def deb64(texte: str) -> bytes:
    return base64.urlsafe_b64decode(texte + "=" * (-len(texte) % 4))


class CleAcces:
    def __init__(self):
        self.cles = {}        # domaine → (identifiant, clé privée) : une paire de clés par site
        self.compteur = 0

    @staticmethod
    def _domaine(origine: str) -> str:
        return origine.split("://", 1)[1].split(":")[0].split("/")[0]

    def _autorise(self, origine: str, rp_id: str) -> None:
        domaine = self._domaine(origine)
        if domaine != rp_id and not domaine.endswith("." + rp_id):
            raise PermissionError(f"le navigateur refuse : {domaine} demande une clé de {rp_id}")

    def _donnees(self, rp_id: str, drapeaux: int) -> bytes:
        self.compteur += 1
        return hashlib.sha256(rp_id.encode()).digest() + bytes([drapeaux]) + struct.pack(">I", self.compteur)

    def _client(self, type_: str, defi: str, origine: str) -> bytes:
        return json.dumps({"type": type_, "challenge": defi, "origin": origine, "crossOrigin": False}).encode()

    def creer(self, options: dict, origine: str) -> dict:
        rp_id = options["rp"]["id"]
        self._autorise(origine, rp_id)
        privee, identifiant = ec.generate_private_key(ec.SECP256R1()), os.urandom(16)
        self.cles[rp_id] = (identifiant, privee)
        p = privee.public_key().public_numbers()
        publique = cbor2.dumps({1: 2, 3: -7, -1: 1, -2: p.x.to_bytes(32, "big"), -3: p.y.to_bytes(32, "big")})
        donnees = self._donnees(rp_id, 0x45) + bytes(16) + struct.pack(">H", 16) + identifiant + publique
        return {"id": b64(identifiant), "rawId": b64(identifiant), "type": "public-key", "response": {
            "clientDataJSON": b64(self._client("webauthn.create", options["challenge"], origine)),
            "attestationObject": b64(cbor2.dumps({"fmt": "none", "attStmt": {}, "authData": donnees}))}}

    def signer(self, options: dict, origine: str) -> dict:
        rp_id = options["rpId"]
        self._autorise(origine, rp_id)
        if rp_id not in self.cles:
            raise KeyError(f"aucune clé pour {rp_id}")
        identifiant, privee = self.cles[rp_id]
        donnees, client = self._donnees(rp_id, 0x05), self._client("webauthn.get", options["challenge"], origine)
        signature = privee.sign(donnees + hashlib.sha256(client).digest(), ec.ECDSA(hashes.SHA256()))
        return {"id": b64(identifiant), "rawId": b64(identifiant), "type": "public-key", "response": {
            "clientDataJSON": b64(client), "authenticatorData": b64(donnees), "signature": b64(signature)}}
