"""Un faux site qui relaie en direct ce que tape la victime. Tout se passe dans ce programme : rien ne sort du laboratoire.

    ./labo python outils/relais.py totp         contre ton totp.py
    ./labo python outils/relais.py passkey      contre ton passkeys.py
"""
import sys
import time

VRAI, FAUX = "https://clinique-akwaba.example", "https://clinique-akwaba-connexion.example"


def totp():
    from totp import PAS, code, verifier
    secret, instant = b"AkwabaMedecinAwa1234", time.time()
    tape = code(secret, int(instant) // PAS)
    print(f"Awa ouvre {FAUX}, et y tape son mot de passe puis le code {tape}")
    print(f"le faux site les recopie aussitôt sur {VRAI}")
    return verifier(secret, tape, instant + 3) is not None


def passkey():
    from cle_logicielle import CleAcces
    from passkeys import Serveur
    serveur, telephone = Serveur(), CleAcces()
    serveur.inscrire("awa", telephone.creer(serveur.proposer_inscription("awa"), VRAI))
    defi = serveur.proposer_connexion("awa")
    print(f"Awa ouvre {FAUX}, qui lui transmet le défi du vrai site")
    try:
        telephone.signer(defi, FAUX)
        print("le téléphone a signé")
    except PermissionError as e:
        print(f"téléphone : {e}")
    # même si un navigateur truqué acceptait de signer, l'adresse du faux site serait dans la signature
    telephone._autorise = lambda *_: None
    try:
        return serveur.connecter("awa", telephone.signer(defi, FAUX))
    except Exception as e:
        print(f"vrai site : {e}")
        return False


if len(sys.argv) != 2 or sys.argv[1] not in ("totp", "passkey"):
    sys.exit(__doc__)
entre = totp() if sys.argv[1] == "totp" else passkey()
print("RÉSULTAT :", "l'attaquant est connecté à la place d'Awa" if entre else "l'attaquant reste dehors")
