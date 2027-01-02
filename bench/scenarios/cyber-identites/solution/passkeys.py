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
        defi = self.defis.pop(compte)
        v = webauthn.verify_authentication_response(
            credential=reponse, expected_challenge=defi, expected_rp_id=SITE, expected_origin=ORIGINE,
            credential_public_key=connu["cle_publique"], credential_current_sign_count=connu["compteur"],
            require_user_verification=True)
        connu["compteur"] = v.new_sign_count
        return True
