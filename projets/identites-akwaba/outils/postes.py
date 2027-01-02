"""Crée tls/ : l'autorité de la clinique, le certificat du proxy, et un certificat par poste de donnees/postes.csv.

poste-inconnu est signé par une autre autorité : c'est l'ordinateur personnel de quelqu'un.
"""
import csv
import datetime
import os

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID as Usage, NameOID

maintenant = datetime.datetime.now(datetime.timezone.utc)


def nom(cn):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def ecrire(fichier, cle, cert):
    with open(f"tls/{fichier}.crt", "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    with open(os.open(f"tls/{fichier}.key", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
        f.write(cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))


def certifier(cn, autorite=None, usage=None):
    cle = ec.generate_private_key(ec.SECP256R1())
    signataire, emetteur = (autorite[0], autorite[1].subject) if autorite else (cle, nom(cn))
    c = (x509.CertificateBuilder().subject_name(nom(cn)).issuer_name(emetteur).public_key(cle.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(maintenant - datetime.timedelta(minutes=5))
         .not_valid_after(maintenant + datetime.timedelta(days=90))
         .add_extension(x509.BasicConstraints(ca=autorite is None, path_length=None), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(cle.public_key()), critical=False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(signataire.public_key()), critical=False))
    if autorite is None:
        c = c.add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
    else:
        c = c.add_extension(x509.ExtendedKeyUsage([usage]), critical=False)
    if usage == Usage.SERVER_AUTH:
        c = c.add_extension(x509.SubjectAlternativeName([x509.DNSName(cn), x509.DNSName("localhost")]), critical=False)
    return cle, c.sign(signataire, hashes.SHA256())


os.makedirs("tls", exist_ok=True)
autorite, ailleurs = certifier("Autorite Clinique Akwaba"), certifier("Autorite inconnue")
ecrire("autorite", *autorite)
ecrire("proxy", *certifier("proxy", autorite, Usage.SERVER_AUTH))
for p in csv.DictReader(open("donnees/postes.csv", encoding="utf-8")):
    ecrire(p["poste"], *certifier(p["poste"], autorite, Usage.CLIENT_AUTH))
ecrire("poste-inconnu", *certifier("poste-medecin", ailleurs, Usage.CLIENT_AUTH))
print("tls/ :", ", ".join(sorted(os.listdir("tls"))))
