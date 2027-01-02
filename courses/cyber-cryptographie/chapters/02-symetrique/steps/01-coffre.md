---
title: Un coffre pour les dossiers
points: 40
checks:
  - name: "coffre/patients.enc se déchiffre à l'identique"
    run: |-
      ./labo sh -c 'python coffre.py dechiffrer coffre/patients.enc /tmp/p && cmp /tmp/p donnees/patients.csv && echo identique'
    expect:
      equals: "identique"
  - name: "Le contenu n'est plus lisible"
    run: |-
      grep -ac 'paludisme' coffre/patients.enc
    expect:
      equals: "0"
  - name: "Chiffrer deux fois le même fichier donne deux résultats différents : le nonce est neuf"
    run: |-
      ./labo sh -c 'for i in 1 2 3; do python coffre.py chiffrer donnees/patients.csv /tmp/$i; head -c 12 /tmp/$i | od -An -tx1; done' | sort -u | wc -l | xargs
    expect:
      equals: "3"
  - name: "Un seul octet modifié, et le coffre refuse d'ouvrir"
    run: |-
      ./labo python -c "
      import subprocess, sys
      d = bytearray(open('coffre/patients.enc', 'rb').read()); d[200] ^= 1; open('/tmp/f', 'wb').write(d)
      print('refusé' if subprocess.run([sys.executable, 'coffre.py', 'dechiffrer', '/tmp/f', '/tmp/g'], capture_output=True).returncode else 'accepté')"
    expect:
      equals: "refusé"
hints:
  - "nonce = secrets.token_bytes(12), à l'intérieur de la fonction : il en faut un par appel."
  - "Le nonce est rangé devant : nonce, chiffre = coffre[:12], coffre[12:]"
---

La clinique veut chiffrer la liste des patients avant de la sauvegarder. Une clé neuve, puis `coffre.py` à compléter :

```bash
cd ~/crypto-akwaba && mkdir -p coffre
./labo openssl rand -out cles/coffre.key 32 && chmod 600 cles/coffre.key
```

```python
"""Chiffre et déchiffre un fichier avec AES-256-GCM.

    ./labo python coffre.py chiffrer   CLAIR COFFRE
    ./labo python coffre.py dechiffrer COFFRE CLAIR
"""
import secrets
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

CONTEXTE = b"clinique-akwaba/coffre/v1"      # non secret, mais authentifié : lie le fichier à son usage
aes = AESGCM(Path("cles/coffre.key").read_bytes())


def chiffrer(clair: bytes) -> bytes:
    # à toi : nonce : 12 octets tirés au hasard, neufs à chaque appel (module secrets)
    return nonce + aes.encrypt(nonce, clair, CONTEXTE)


def dechiffrer(coffre: bytes) -> bytes:
    # à toi : sépare coffre en nonce et chiffre
    return aes.decrypt(nonce, chiffre, CONTEXTE)


action, source, cible = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
try:
    cible.write_bytes({"chiffrer": chiffrer, "dechiffrer": dechiffrer}[action](source.read_bytes()))
except InvalidTag:
    sys.exit("REFUSÉ : mauvaise clé, ou fichier modifié")
```

```bash
cd ~/crypto-akwaba
./labo python coffre.py chiffrer donnees/patients.csv coffre/patients.enc
ls -l donnees/patients.csv coffre/patients.enc
./labo sh -c 'python coffre.py dechiffrer coffre/patients.enc /tmp/p && head -n 3 /tmp/p'
```

Le coffre fait **28 octets** de plus que l'original : 12 pour le nonce, 16 pour le sceau que GCM ajoute à la fin.

Modifie un octet du coffre et rouvre-le : `REFUSÉ`. Remarque que le programme n'écrit **rien** dans ce cas. Ne montre jamais un contenu « à moitié déchiffré », même avec un avertissement : quelqu'un s'en servirait.
