---
title: Des règles qui refusent par défaut
points: 45
checks:
  - name: "Chaque métier fait son travail, et seulement le sien"
    run: |-
      ./labo python - <<'PY'
      from droits import autorise
      d = {"id": "D-1", "medecin": "awa", "prescripteur": "awa"}
      gens = {"awa": ["medecin"], "yves": ["medecin"], "koffi": ["accueil"], "serge": ["pharmacien"], "mariam": ["admin-dossiers"]}
      actions = ["lire-rendezvous", "lire-dossier", "prescrire", "delivrer", "supprimer-dossier"]
      for c, r in gens.items():
          print(c, "".join("x" if autorise({"compte": c, "roles": r, "amr": ["pwd", "otp"]}, a, d) else "-" for a in actions), end=" ")
      PY
    expect:
      equals: "awa xxx-- yves ----- koffi x---- serge ---x- mariam ----x"
  - name: "Le prescripteur ne délivre pas, même avec les deux rôles ; et supprimer exige deux preuves"
    run: |-
      ./labo python - <<'PY'
      from droits import autorise
      d = {"id": "D-1", "medecin": "awa", "prescripteur": "serge"}
      print(bool(autorise({"compte": "serge", "roles": ["medecin", "pharmacien"], "amr": ["pwd", "otp"]}, "delivrer", d)),
            bool(autorise({"compte": "mariam", "roles": ["admin-dossiers"], "amr": ["pwd"]}, "supprimer-dossier", d)))
      PY
    expect:
      equals: "False False"
  - name: "Une action inconnue, ou une personne sans rôle : refus, sans erreur"
    run: |-
      ./labo python - <<'PY'
      from droits import autorise
      d = {"id": "D-1", "medecin": "awa", "prescripteur": "awa"}
      tous = {"compte": "awa", "roles": ["medecin", "accueil", "pharmacien", "admin-dossiers"], "amr": ["pwd", "otp"]}
      print(bool(autorise(tous, "action-inventee", d)), bool(autorise({"compte": "awa", "roles": [], "amr": []}, "lire-dossier", d)))
      PY
    expect:
      equals: "False False"
hints:
  - "REGLES[\"lire-dossier\"] = {\"medecin\": son_patient} : la fonction, sans parenthèses. Elle sera appelée plus tard."
  - "REGLES.get(action, {}) rend un dictionnaire vide pour une action inconnue ; any(…) sur rien rend False : c'est le refus par défaut."
  - "any(role in qui[\"roles\"] and condition(qui, dossier) for role, condition in conditions.items())"
---

Les règles de la clinique :

- l'accueil voit les **rendez-vous** de tous, et rien d'autre ;
- le médecin voit les rendez-vous et les dossiers de **ses** patients, et prescrit pour eux ;
- le pharmacien **délivre**, sauf s'il a prescrit lui-même ;
- l'administrateur **supprime** un dossier, avec deux preuves. Il ne peut pas le **lire** : gérer un système ne donne pas le droit de voir son contenu.

**À toi** : écris `droits.py`.

```python
"""Qui peut faire quoi, sur quel dossier. Tout ce qui n'est pas écrit ici est refusé."""


def son_patient(qui, dossier):
    return dossier["medecin"] == qui["compte"]


def pas_le_prescripteur(qui, dossier):
    return dossier["prescripteur"] != qui["compte"]


def double_preuve(qui, dossier):
    return "otp" in qui["amr"]


def toujours(qui, dossier):
    return True


# action → rôle → condition sur la personne et le dossier
REGLES = {
    "lire-rendezvous": {"accueil": toujours, "medecin": son_patient},
    # à toi : lire-dossier et prescrire : le médecin, pour ses patients
    # à toi : delivrer : le pharmacien, s'il n'est pas le prescripteur
    # à toi : supprimer-dossier : l'administrateur, connecté avec deux preuves
}


def autorise(qui: dict, action: str, dossier: dict) -> bool:
    """qui : {"compte": …, "roles": […], "amr": […]}"""
    conditions = REGLES.get(action, {})
    # à toi : vrai si l'un de ses rôles a une condition pour cette action, et qu'elle est remplie ; faux sinon
```
