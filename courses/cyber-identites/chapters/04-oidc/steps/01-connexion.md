---
title: Se connecter avec Keycloak
points: 40
checks:
  - name: "Koffi se connecte, et reçoit ses trois jetons"
    run: |-
      ./enligne python -c "
      from connexion import connecter
      t = connecter('koffi', 'koffi-mot-de-passe-du-labo')
      print(t['token_type'], all(t.get(n) for n in ('access_token', 'id_token', 'refresh_token')))"
    expect:
      equals: "Bearer True"
  - name: "Chaque demande a un état et un défi PKCE neufs, et le défi est bien celui du vérificateur"
    run: |-
      ./enligne python -c "
      import base64, hashlib, connexion, urllib.parse as u
      d = [connexion.preparer() for _ in range(2)]
      q = [dict(u.parse_qsl(u.urlsplit(x[0]).query)) for x in d]
      bon = all(p['code_challenge'] == base64.urlsafe_b64encode(hashlib.sha256(x[2].encode()).digest()).decode().rstrip('=') and p['code_challenge_method'] == 'S256' for p, x in zip(q, d))
      print(bon, q[0]['state'] != q[1]['state'], d[0][2] != d[1][2])"
    expect:
      equals: "True True True"
  - name: "Un retour avec un autre état est refusé, avant tout échange"
    run: |-
      ./enligne python -c "
      import connexion
      try: connexion.lire_retour(connexion.RETOUR + '?state=autre&code=abc', 'attendu'); print('accepté')
      except ValueError: print('refusé', connexion.lire_retour(connexion.RETOUR + '?state=attendu&code=abc', 'attendu'))"
    expect:
      equals: "refusé abc"
  - name: "Un code volé ne vaut rien sans le vérificateur"
    run: |-
      ./enligne python -c "
      import connexion, urllib.error
      from navigateur import se_connecter
      a, e, v = connexion.preparer()
      code = connexion.lire_retour(se_connecter(a, 'koffi', 'koffi-mot-de-passe-du-labo'), e)
      try: connexion.echanger(code, 'x' * 64); print('accepté')
      except urllib.error.HTTPError as r: print('refusé', r.code)"
    expect:
      equals: "refusé 400"
hints:
  - "« No such container: identites-keycloak » : docker compose up -d --wait keycloak (environ une minute la première fois)."
  - "Le défi : base64.urlsafe_b64encode(hashlib.sha256(verificateur.encode()).digest()).rstrip(b\"=\").decode()"
  - "« PKCE verification failed » ou « code_verifier missing » : champs[\"code_verifier\"] = verificateur."
  - "« Invalid username or password » avec le bon mot de passe : après plusieurs échecs, Keycloak bloque le compte une minute ou plus. Attends un peu."
---

**Keycloak** est un fournisseur d'identité libre, très utilisé en entreprise. Le domaine `akwaba` est déjà réglé : quatre employés, quatre rôles, et l'application `rendezvous`.

```bash
cd ~/identites-akwaba
docker compose up -d --wait keycloak
curl -s http://127.0.0.1:8046/realms/akwaba/.well-known/openid-configuration | python3 -m json.tool | head -n 12
```

Cette adresse est standard : toutes les bibliothèques y trouvent les autres. La console est sur <http://127.0.0.1:8046/admin> (compte `admin`, mot de passe dans `compose.yaml`) : choisis le domaine `akwaba` et visite **Users**, **Clients** et **Realm roles**.

**À toi** : écris `connexion.py`. Ici, `outils/navigateur.py` remplit la page de connexion à ta place.

```python
"""Se connecter avec le flux « code d'autorisation » et PKCE, comme le fait l'application des rendez-vous."""
import base64
import hashlib
import json
import secrets
import sys
import urllib.parse
import urllib.request

from navigateur import se_connecter

SERVEUR = "http://127.0.0.1:8046/realms/akwaba/protocol/openid-connect"
CLIENT = "rendezvous"
RETOUR = "http://127.0.0.1:8048/retour"


def preparer() -> tuple[str, str, str]:
    """L'adresse de connexion, l'état attendu au retour, et le vérificateur PKCE gardé secret."""
    etat = secrets.token_urlsafe(24)
    verificateur = secrets.token_urlsafe(48)
    # à toi : defi : le SHA-256 du vérificateur, en base64 pour URL, sans les « = » de la fin
    demande = {"client_id": CLIENT, "response_type": "code", "scope": "openid", "redirect_uri": RETOUR,
               "state": etat, "code_challenge": defi, "code_challenge_method": "S256"}
    return SERVEUR + "/auth?" + urllib.parse.urlencode(demande), etat, verificateur


def lire_retour(adresse: str, etat: str) -> str:
    """Le code rapporté par le navigateur, si ce retour répond bien à NOTRE demande."""
    recu = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(adresse).query))
    # à toi : refuser (ValueError) si state n'est pas l'état attendu
    return recu["code"]


def echanger(code: str, verificateur: str) -> dict:
    """Échange le code contre les jetons, directement avec le serveur."""
    champs = {"grant_type": "authorization_code", "client_id": CLIENT, "redirect_uri": RETOUR, "code": code}
    # à toi : ajouter à champs le code_verifier
    with urllib.request.urlopen(SERVEUR + "/token", urllib.parse.urlencode(champs).encode(), timeout=20) as r:
        return json.load(r)


def connecter(compte: str, mot_de_passe: str, secret_totp: str | None = None) -> dict:
    adresse, etat, verificateur = preparer()
    return echanger(lire_retour(se_connecter(adresse, compte, mot_de_passe, secret_totp), etat), verificateur)


if __name__ == "__main__":
    print(json.dumps(connecter(*sys.argv[1:4]), indent=2))
```

```bash
cd ~/identites-akwaba
./enligne python connexion.py koffi koffi-mot-de-passe-du-labo | cut -c1-120
```

`./enligne` partage le réseau du conteneur Keycloak : l'atelier le voit donc à la même adresse que ton navigateur.
