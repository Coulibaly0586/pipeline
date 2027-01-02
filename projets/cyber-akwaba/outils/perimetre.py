"""Dit si une cible peut être testée, d'après une autorisation signée.

    python3 outils/perimetre.py cadre/autorisation.txt 127.0.0.1:8040 [AAAA-MM-JJ]

Sans autorisation claire, la réponse est toujours non.
"""

import datetime
import sys
from pathlib import Path


def lire(chemin: str) -> dict[str, str]:
    lignes = (l.split("#")[0].partition(":") for l in Path(chemin).read_text(encoding="utf-8").splitlines())
    return {cle.strip(): valeur.strip() for cle, deux_points, valeur in lignes if deux_points}


def liste(valeur: str) -> list[str]:
    return [v.strip() for v in valeur.split(",") if v.strip()]


def decision(a: dict[str, str], cible: str, jour: datetime.date) -> str:
    for champ in ("client", "signataire", "cibles", "debut", "fin", "contact_urgence"):
        if not a.get(champ):
            return f"NON : « {champ} » manque dans l'autorisation"
    debut, fin = (datetime.date.fromisoformat(a[c]) for c in ("debut", "fin"))
    if not debut <= jour <= fin:
        return f"NON : hors des dates autorisées ({debut} au {fin})"
    if cible in liste(a.get("exclusions", "")):
        return "NON : cible explicitement exclue"
    if cible not in liste(a["cibles"]):
        return "NON : cible absente de l'autorisation"
    return "OUI"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    jour = datetime.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.date.today()
    print(decision(lire(sys.argv[1]), sys.argv[2], jour))
