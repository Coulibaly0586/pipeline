---
title: Vérifier un jeton
points: 40
checks:
  - name: "jeton.py accepte le jeton authentique, et refuse les huit faux"
    run: |-
      ./labo python outils/faux_jetons.py | awk '{ print $1 "=" $2 }' | xargs
    expect:
      equals: "authentique=accepté expire=refusé autre-audience=refusé autre-emetteur=refusé sans-echeance=refusé autre-signature=refusé contenu-change=refusé sans-algorithme=refusé cle-publique-en-hmac=refusé"
  - name: "Il accepte un vrai jeton de Keycloak, et y lit le compte, le rôle et les preuves"
    run: |-
      ./enligne python -c "
      from connexion import connecter; from jeton import verifier
      c = verifier(connecter('koffi', 'koffi-mot-de-passe-du-labo')['access_token'])
      print(c['preferred_username'], c['realm_access']['roles'], c['amr'])"
    expect:
      equals: "koffi ['accueil'] ['pwd']"
  - name: "Le jeton d'identité, destiné à l'application, n'ouvre pas l'API"
    run: |-
      ./enligne python -c "
      from connexion import connecter; from jeton import verifier
      try: verifier(connecter('koffi', 'koffi-mot-de-passe-du-labo')['id_token']); print('accepté')
      except Exception as e: print('refusé', type(e).__name__)"
    expect:
      equals: "refusé InvalidAudienceError"
hints:
  - "jwt.decode(jeton, cle, algorithms=[\"RS256\"], issuer=EMETTEUR, audience=\"api-dossiers\", options={\"require\": [\"exp\", \"iat\", \"sub\"]})"
  - "N'attrape pas les exceptions : c'est à celui qui appelle de répondre 401."
---

L'API des dossiers ne connaît aucun mot de passe. Elle reçoit un jeton, et doit décider seule s'il est bon.

Regarde d'abord ce qu'il contient, **sans rien vérifier** :

```bash
cd ~/identites-akwaba
./enligne python - <<'PY'
import json, jwt
from connexion import connecter
t = connecter("awa", "awa-mot-de-passe-du-labo", "AKWABAMEDECINAWA")["access_token"]
print(json.dumps(jwt.decode(t, options={"verify_signature": False}), indent=1, ensure_ascii=False))
PY
```

Repère `iss`, `aud`, `exp`, `realm_access`, et `amr` : les preuves données (`pwd` et `otp` pour Awa).

**À toi** : écris `jeton.py`.

```python
"""Vérifier un jeton d'accès avant de croire ce qu'il contient."""
import os

import jwt

EMETTEUR = "http://127.0.0.1:8046/realms/akwaba"
_cles = jwt.PyJWKClient(os.environ.get("CLES", EMETTEUR + "/protocol/openid-connect/certs"))


def verifier(jeton: str, cle=None) -> dict:
    """Le contenu du jeton ; une exception s'il ne doit pas être accepté ici."""
    cle = cle or _cles.get_signing_key_from_jwt(jeton)      # la clé publique annoncée par Keycloak
    # à toi : jwt.decode, avec l'algorithme RS256 imposé, l'émetteur, l'audience « api-dossiers », et exp, iat, sub exigés
```

Puis soumets-lui huit faux, dont les deux attaques classiques sur l'algorithme :

```bash
cd ~/identites-akwaba
./labo python outils/faux_jetons.py
```
