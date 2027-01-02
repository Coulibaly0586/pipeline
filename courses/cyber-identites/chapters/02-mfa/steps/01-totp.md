---
title: Programmer les codes à usage unique
points: 45
checks:
  - name: "totp.py donne les codes des exemples officiels de la RFC 6238"
    run: |-
      ./labo python -c "
      from totp import code
      s = b'12345678901234567890'
      print(' '.join(code(s, t // 30, 8) for t in (59, 1111111109, 1111111111, 1234567890, 2000000000, 20000000000)))"
    expect:
      equals: "94287082 07081804 14050471 89005924 69279037 65353130"
  - name: "Une tranche d'écart est tolérée, pas deux"
    run: |-
      ./labo python -c "
      from totp import code, verifier
      s = b'12345678901234567890'
      print([verifier(s, code(s, p), 3000) for p in (98, 99, 100, 101, 102)])"
    expect:
      equals: "[None, 99, 100, 101, None]"
  - name: "Un code déjà utilisé, ou plus ancien que le dernier accepté, est refusé"
    run: |-
      ./labo python -c "
      from totp import code, verifier
      s = b'12345678901234567890'
      print(verifier(s, code(s, 100), 3000, 100), verifier(s, code(s, 99), 3000, 100), verifier(s, code(s, 101), 3000, 100), verifier(s, '', 3000))"
    expect:
      equals: "None None 101 None"
hints:
  - "h = hmac.new(secret, struct.pack(\">Q\", pas), hashlib.sha1).digest()"
  - "Déjà utilisé : if pas <= dernier_pas: continue, avant de comparer le code."
  - "hmac.compare_digest attend des octets : compare code(…).encode() et saisi.encode()."
---

Ce calcul tourne dans toutes les applications d'authentification.

**À toi** : crée `totp.py`.

```python
"""Les codes à usage unique des applications d'authentification (RFC 6238)."""
import base64
import hashlib
import hmac
import struct
import sys
import time

PAS = 30          # secondes


def code(secret: bytes, pas: int, chiffres: int = 6) -> str:
    """Le code du pas de temps demandé (pas = instant // 30)."""
    # à toi : h : le HMAC-SHA1 du numéro de pas, écrit sur 8 octets (struct ">Q")
    debut = h[-1] & 0x0F                                                 # les 4 derniers bits disent où lire
    nombre = int.from_bytes(h[debut:debut + 4], "big") & 0x7FFFFFFF      # 4 octets, sans le bit de signe
    return str(nombre % 10 ** chiffres).zfill(chiffres)


def verifier(secret: bytes, saisi: str, instant: float, dernier_pas: int = -1):
    """Le pas du code accepté, à retenir pour la fois suivante ; None si le code est refusé."""
    actuel = int(instant) // PAS
    for pas in (actuel - 1, actuel, actuel + 1):                         # une horloge peut être en retard ou en avance
        # à toi : passer les pas déjà utilisés, ou plus anciens que le dernier accepté
        # à toi : comparer en temps constant, et rendre le pas si c'est le bon
    return None


if __name__ == "__main__":
    print(code(base64.b32decode(sys.argv[1]), int(time.time()) // PAS))
```

SHA-1 est abandonné pour les signatures, mais il reste sûr **dans un HMAC**, et c'est lui que presque toutes les applications utilisent.

Le secret d'Awa dans le laboratoire est `AKWABAMEDECINAWA`. Ajoute-le à l'application de ton téléphone (saisie manuelle), et compare :

```bash
cd ~/identites-akwaba
./labo python totp.py AKWABAMEDECINAWA
```
