---
title: La décision
points: 40
checks:
  - name: "Le bon poste, à jour, avec sa propriétaire : accordé. Inconnu, prêté, ancien ou non chiffré : refusé"
    run: |-
      ./labo python - <<'PY'
      from acces_zt import decider
      awa = {"compte": "awa", "roles": ["medecin"], "amr": ["pwd", "otp"]}
      p = {"poste": "p", "responsable": "awa", "chiffre": "oui", "correctifs": "2026-12-20"}
      cas = [p, None, {**p, "responsable": "koffi"}, {**p, "correctifs": "2026-11-20"}, {**p, "chiffre": "non"}]
      print(*["oui" if decider(awa, c, "GET", "/dossiers/D-101")[0] is True else "non" for c in cas])
      PY
    expect:
      equals: "oui non non non non"
  - name: "Modifier demande deux preuves, lire non"
    run: |-
      ./labo python - <<'PY'
      from acces_zt import decider
      p = {"poste": "p", "responsable": "koffi", "chiffre": "oui", "correctifs": "2026-12-20"}
      q = lambda *amr: {"compte": "koffi", "roles": ["accueil"], "amr": list(amr)}
      print(*["oui" if decider(q(*a), p, m, "/x")[0] is True else "non" for a, m in ((["pwd"], "GET"), (["pwd"], "POST"), (["pwd"], "DELETE"), (["pwd"], "PATCH"), (["pwd", "otp"], "POST"))])
      PY
    expect:
      equals: "oui non non non oui"
  - name: "Chaque refus dit pourquoi, et les raisons sont différentes"
    run: |-
      ./labo python - <<'PY'
      from acces_zt import decider
      q = {"compte": "awa", "roles": ["medecin"], "amr": ["pwd"]}
      p = {"poste": "p", "responsable": "awa", "chiffre": "oui", "correctifs": "2026-12-20"}
      r = {decider(q, None, "GET", "/")[1], decider(q, {**p, "responsable": "x"}, "GET", "/")[1], decider(q, {**p, "chiffre": "non"}, "GET", "/")[1], decider(q, p, "POST", "/")[1]}
      print(len(r), all(len(x) >= 8 for x in r))
      PY
    expect:
      equals: "4 True"
hints:
  - "Chaque refus est un return : return False, \"poste inconnu\""
  - "Commence par poste is None : les lignes suivantes lisent poste[…], et planteraient."
  - "Le 2026-11-20 est à 43 jours du 2 janvier 2027 : sain(poste) rend déjà False."
---

`decider` reçoit la personne (d'après son jeton), le poste (d'après son certificat et l'inventaire `donnees/postes.csv`), et la requête.

**À toi** : crée `acces_zt.py`, et complète les quatre refus.

```python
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
    # à toi : refuser un poste inconnu
    # à toi : refuser un poste qui appartient à quelqu'un d'autre
    # à toi : refuser un poste qui n'est pas sain
    # à toi : refuser toute méthode autre que GET sans « otp » dans qui["amr"]
    return True, "accordé"
```

Ce fichier ne remplace pas `droits.py`. La porte d'entrée vérifie le contexte, l'API vérifie le droit sur **ce** dossier : deux contrôles, à deux endroits.
