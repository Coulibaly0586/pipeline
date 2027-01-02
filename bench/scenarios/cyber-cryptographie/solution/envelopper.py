"""Chiffre un fichier pour un destinataire, avec sa seule clé publique (chiffrement hybride).

    ./labo python envelopper.py fermer CLAIR ENVELOPPE cles/lagune.pub
    ./labo python envelopper.py ouvrir ENVELOPPE CLAIR cles/lagune.key
"""
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


def cle_aes(secret_partage: bytes, ephemere: bytes, destinataire: bytes) -> bytes:
    """Le secret partagé n'est pas une clé : HKDF en dérive une, liée aux deux clés publiques."""
    return HKDF(hashes.SHA256(), 32, salt=None, info=b"akwaba/enveloppe/v1" + ephemere + destinataire).derive(secret_partage)


def fermer(clair: bytes, publique: X25519PublicKey) -> bytes:
    jetable = X25519PrivateKey.generate()
    ephemere = jetable.public_key().public_bytes_raw()
    secret = jetable.exchange(publique)
    cle = cle_aes(secret, ephemere, publique.public_bytes_raw())
    return ephemere + AESGCM(cle).encrypt(bytes(12), clair, None)      # nonce fixe permis : cette clé ne sert qu'une fois


def ouvrir(enveloppe: bytes, privee: X25519PrivateKey) -> bytes:
    ephemere, chiffre = enveloppe[:32], enveloppe[32:]
    secret = privee.exchange(X25519PublicKey.from_public_bytes(ephemere))
    cle = cle_aes(secret, ephemere, privee.public_key().public_bytes_raw())
    return AESGCM(cle).decrypt(bytes(12), chiffre, None)


if __name__ == "__main__":
    action, source, cible, pem = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]).read_bytes()
    try:
        if action == "fermer":
            cible.write_bytes(fermer(source.read_bytes(), serialization.load_pem_public_key(pem)))
        else:
            cible.write_bytes(ouvrir(source.read_bytes(), serialization.load_pem_private_key(pem, None)))
    except InvalidTag:
        sys.exit("REFUSÉ : mauvaise clé, ou enveloppe modifiée")
