"""La décision, à chaque requête : qui, depuis quel poste, pour quoi faire."""
from datetime import date

AUJOURDHUI = date(2027, 1, 2)         # fixée pour le laboratoire ; en vrai : date.today()
CORRECTIFS = 30                       # jours : au-delà, le poste n'est plus à jour


def sain(poste: dict) -> bool:
    """Le disque est chiffré, et les correctifs datent de moins de 30 jours."""
    age = (AUJOURDHUI - date.fromisoformat(poste["correctifs"])).days
    return poste["chiffre"] == "oui" and age <= CORRECTIFS


def decider(qui: dict, poste: dict | None, methode: str, chemin: str) -> tuple[bool, str]:
    """(accord, raison). poste vaut None si aucun certificat connu n'a été présenté."""
    if poste is None:
        return False, "poste inconnu"
    if poste["responsable"] != qui["compte"]:
        return False, "ce poste est celui de quelqu'un d'autre"
    if not sain(poste):
        return False, "poste non conforme"
    if methode != "GET" and "otp" not in qui["amr"]:
        return False, "deuxième preuve demandée"
    return True, "accordé"
