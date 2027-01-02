"""Joue un navigateur : ouvre l'adresse de connexion, remplit le formulaire, et affiche l'adresse de retour.

    python3 outils/navigateur.py URL COMPTE MOT_DE_PASSE [SECRET_TOTP]

Le code à usage unique est calculé à partir du secret, comme le ferait le téléphone.
"""
import base64
import hashlib
import hmac
import html
import http.cookiejar
import re
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


class SansSuite(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def code_totp(secret: str) -> str:
    cle = base64.b32decode(secret)
    h = hmac.new(cle, struct.pack(">Q", int(time.time()) // 30), hashlib.sha1).digest()
    d = h[-1] & 15
    return f"{(int.from_bytes(h[d:d + 4], 'big') & 0x7FFFFFFF) % 10**6:06d}"


def se_connecter(url: str, compte: str, mot: str, secret: str | None = None) -> str:
    # comme un vrai navigateur, accepter les cookies « Secure » en HTTP sur 127.0.0.1, qui ne quitte pas la machine
    regles = http.cookiejar.DefaultCookiePolicy(secure_protocols=("http", "https"))
    nav = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar(regles)), SansSuite)

    def demander(adresse, champs=None):
        try:
            r = nav.open(adresse, urllib.parse.urlencode(champs).encode() if champs else None, timeout=20)
            return r.status, r.headers, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read().decode(errors="replace")

    etape, (code, entetes, page) = 0, demander(url)
    while True:
        if code in (302, 303):
            suite = entetes["Location"]
            if "code=" in suite or "error=" in suite:
                return suite
            code, entetes, page = demander(urllib.parse.urljoin(url, suite))
            continue
        action = re.search(r'<form[^>]*action="([^"]+)"', page)
        demande_code = 'name="otp"' in page
        if code != 200 or not action or etape == 3 or (etape == 1 and not demande_code):
            erreur = re.search(r'(?:kc-feedback-text|helper-text__item-text)[^>]*>\s*([^<\s][^<]*)', page)
            sys.exit("connexion refusée : " + (html.unescape(erreur[1]).strip() if erreur else f"réponse {code}"))
        if demande_code:
            if not secret:
                sys.exit("connexion refusée : un code à usage unique est demandé")
            if etape == 2:        # un code ne sert qu'une fois : s'il vient d'être utilisé, attendre le suivant
                print("code déjà utilisé : j'attends le suivant", file=sys.stderr)
                time.sleep(31 - time.time() % 30)
            champs, etape = {"otp": code_totp(secret)}, max(2, etape + 1)
        else:
            champs, etape = {"username": compte, "password": mot}, 1
        code, entetes, page = demander(html.unescape(action[1]), champs)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    print(se_connecter(*sys.argv[1:5]))
