---
title: Le côté serveur
points: 45
checks:
  - name: "Awa enregistre sa clé, puis se connecte deux fois"
    run: |-
      ./labo python -c "
      from cle_logicielle import CleAcces; from passkeys import Serveur, ORIGINE
      s, k = Serveur(), CleAcces()
      s.inscrire('awa', k.creer(s.proposer_inscription('awa'), ORIGINE))
      print([s.connecter('awa', k.signer(s.proposer_connexion('awa'), ORIGINE)) for _ in range(2)])"
    expect:
      equals: "[True, True]"
  - name: "Une réponse déjà utilisée est refusée, même si le site relance une connexion"
    run: |-
      ./labo python -c "
      from cle_logicielle import CleAcces; from passkeys import Serveur, ORIGINE
      s, k = Serveur(), CleAcces()
      s.inscrire('awa', k.creer(s.proposer_inscription('awa'), ORIGINE))
      r = k.signer(s.proposer_connexion('awa'), ORIGINE); s.connecter('awa', r)
      n = 0
      for relance in (False, True):
          if relance: s.proposer_connexion('awa')
          try: s.connecter('awa', r)
          except Exception: n += 1
      print(n, 'refus sur 2')"
    expect:
      equals: "2 refus sur 2"
  - name: "La clé de Koffi n'ouvre pas le compte d'Awa, et une fausse adresse est refusée"
    run: |-
      ./labo python -c "
      from cle_logicielle import CleAcces; from passkeys import Serveur, ORIGINE
      s, awa, koffi = Serveur(), CleAcces(), CleAcces()
      for n, k in (('awa', awa), ('koffi', koffi)): s.inscrire(n, k.creer(s.proposer_inscription(n), ORIGINE))
      awa._autorise = lambda *x: None
      refus = 0
      for k, o in ((koffi, ORIGINE), (awa, 'https://clinique-akwaba-connexion.example')):
          try: s.connecter('awa', k.signer(s.proposer_connexion('awa'), o))
          except Exception: refus += 1
      print(refus, 'refus sur 2')"
    expect:
      equals: "2 refus sur 2"
hints:
  - "defi = self.defis.pop(compte) : pop rend la valeur ET l'enlève du dictionnaire."
  - "verify_authentication_response(credential=reponse, expected_challenge=defi, expected_rp_id=SITE, expected_origin=ORIGINE, credential_public_key=…, credential_current_sign_count=…, require_user_verification=True)"
---

`outils/cle_logicielle.py` joue le téléphone et le navigateur. Lis-le : tout ce que fait une clé d'accès tient en soixante lignes.

```bash
cd ~/identites-akwaba
sed -n '40,90p' outils/cle_logicielle.py
```

**À toi** : écris le serveur, `passkeys.py`. L'inscription est donnée ; complète la connexion, avec la bibliothèque `webauthn`.

```python
"""Le côté serveur des clés d'accès : enregistrer une clé, puis vérifier une connexion."""
import json

import webauthn
from webauthn.helpers.structs import AuthenticatorSelectionCriteria, UserVerificationRequirement

SITE = "clinique-akwaba.example"               # le domaine auquel les clés sont liées
ORIGINE = "https://clinique-akwaba.example"    # l'adresse exacte du site
EXIGEE = UserVerificationRequirement.REQUIRED  # empreinte digitale ou code de l'appareil obligatoire


class Serveur:
    def __init__(self):
        self.comptes = {}        # compte → clé publique et compteur : rien de secret
        self.defis = {}          # compte → défi en attente

    def proposer_inscription(self, compte: str) -> dict:
        o = webauthn.generate_registration_options(rp_id=SITE, rp_name="Clinique Akwaba", user_name=compte,
                                                   authenticator_selection=AuthenticatorSelectionCriteria(user_verification=EXIGEE))
        self.defis[compte] = o.challenge
        return json.loads(webauthn.options_to_json(o))

    def inscrire(self, compte: str, reponse: dict) -> None:
        v = webauthn.verify_registration_response(credential=reponse, expected_challenge=self.defis.pop(compte),
                                                  expected_rp_id=SITE, expected_origin=ORIGINE, require_user_verification=True)
        self.comptes[compte] = {"cle_publique": v.credential_public_key, "compteur": v.sign_count}

    def proposer_connexion(self, compte: str) -> dict:
        o = webauthn.generate_authentication_options(rp_id=SITE, user_verification=EXIGEE)
        self.defis[compte] = o.challenge
        return json.loads(webauthn.options_to_json(o))

    def connecter(self, compte: str, reponse: dict) -> bool:
        """Lève une exception si la preuve n'est pas bonne."""
        connu = self.comptes[compte]
        # à toi : defi : le défi en attente, retiré pour ne servir qu'une fois
        # à toi : v : webauthn.verify_authentication_response, avec le défi, le site, l'origine, la clé publique et le compteur connus
        connu["compteur"] = v.new_sign_count
        return True
```
