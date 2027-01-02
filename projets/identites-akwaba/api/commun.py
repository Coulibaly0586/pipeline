"""Recharge ton code à chaque requête : pas besoin de redémarrer les conteneurs quand tu modifies un fichier."""
import importlib
import json
import sys

sys.path.insert(0, "/travail")


def charger(nom):
    sys.modules.pop(nom, None)
    importlib.invalidate_caches()
    return importlib.import_module(nom)


def identite(entetes):
    """Le contenu vérifié du jeton, ou None."""
    type_, _, jeton = entetes.get("Authorization", "").partition(" ")
    if type_ != "Bearer" or not jeton:
        return None
    try:
        return charger("jeton").verifier(jeton)
    except Exception as e:
        print(json.dumps({"jeton": "refusé", "raison": f"{type(e).__name__}: {e}"}, ensure_ascii=False))
        return None


def resume(contenu):
    """Ce que les règles ont besoin de savoir sur la personne."""
    return {"compte": contenu["preferred_username"], "roles": contenu.get("realm_access", {}).get("roles", []), "amr": contenu.get("amr", [])}
