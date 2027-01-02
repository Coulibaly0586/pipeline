---
title: Une enveloppe que seul Lagune peut ouvrir
points: 40
checks:
  - name: "coffre/pour-lagune.env s'ouvre avec la clé privée de Lagune"
    run: |-
      ./labo sh -c 'python envelopper.py ouvrir coffre/pour-lagune.env /tmp/p cles/lagune.key && cmp /tmp/p donnees/patients.csv && echo identique'
    expect:
      equals: "identique"
  - name: "Une autre clé privée ne l'ouvre pas, pas même celle de l'expéditeur"
    run: |-
      ./labo sh -c 'openssl genpkey -algorithm X25519 -out /tmp/autre.key; python envelopper.py ouvrir coffre/pour-lagune.env /tmp/p /tmp/autre.key 2>&1'
    expect:
      equals: "REFUSÉ : mauvaise clé, ou enveloppe modifiée"
  - name: "Chaque envoi utilise une clé éphémère neuve"
    run: |-
      ./labo sh -c 'for i in 1 2 3; do python envelopper.py fermer donnees/perfusion.txt /tmp/$i cles/lagune.pub; head -c 32 /tmp/$i | od -An -v -tx1 | tr -d "\n"; echo; done' | sort -u | wc -l | xargs
    expect:
      equals: "3"
hints:
  - "jetable = X25519PrivateKey.generate()"
  - "secret = jetable.exchange(publique) pour fermer ; pour ouvrir : secret = privee.exchange(X25519PublicKey.from_public_bytes(ephemere))"
---

Le laboratoire Lagune doit recevoir la liste des patients. Il crée sa paire de clés, et ne donne que la publique :

```bash
cd ~/crypto-akwaba
./labo openssl genpkey -algorithm X25519 -out cles/lagune.key
./labo openssl pkey -in cles/lagune.key -pubout -out cles/lagune.pub
chmod 600 cles/lagune.key
cat cles/lagune.pub
```

(Dans ce labo, tu joues les deux rôles. En vrai, `lagune.key` n'existerait que chez Lagune.)

Complète `envelopper.py` :

```python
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
    # à toi : jetable : une clé privée X25519 neuve, pour ce seul envoi
    ephemere = jetable.public_key().public_bytes_raw()
    # à toi : secret : l'échange entre la clé jetable et la clé publique du destinataire
    cle = cle_aes(secret, ephemere, publique.public_bytes_raw())
    return ephemere + AESGCM(cle).encrypt(bytes(12), clair, None)      # nonce fixe permis : cette clé ne sert qu'une fois


def ouvrir(enveloppe: bytes, privee: X25519PrivateKey) -> bytes:
    ephemere, chiffre = enveloppe[:32], enveloppe[32:]
    # à toi : secret : l'échange entre la clé privée du destinataire et la clé publique éphémère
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
```

```bash
cd ~/crypto-akwaba
./labo python envelopper.py fermer donnees/patients.csv coffre/pour-lagune.env cles/lagune.pub
./labo sh -c 'python envelopper.py ouvrir coffre/pour-lagune.env /tmp/p cles/lagune.key && head -n 2 /tmp/p'
```

Une fois l'enveloppe fermée, la clinique elle-même ne peut plus l'ouvrir : la clé jetable a été oubliée.

> Ce nonce fixe, `bytes(12)`, devrait te faire sursauter après le chapitre 2. Il est permis ici **pour une seule raison** : la clé AES est neuve à chaque envoi. Une règle se transgresse quand on sait exactement pourquoi elle existe, et qu'on l'écrit en commentaire.

Une question reste ouverte : Lagune sait-elle **qui** lui a envoyé cette enveloppe ? Non. Sa clé publique est publique : n'importe qui peut lui écrire.
