"""Qui peut faire quoi, sur quel dossier. Tout ce qui n'est pas écrit ici est refusé."""


def son_patient(qui, dossier):
    return dossier["medecin"] == qui["compte"]


def pas_le_prescripteur(qui, dossier):
    return dossier["prescripteur"] != qui["compte"]


def double_preuve(qui, dossier):
    return "otp" in qui["amr"]


def son_patient_et_double_preuve(qui, dossier):
    return son_patient(qui, dossier) and double_preuve(qui, dossier)


def toujours(qui, dossier):
    return True


# action → rôle → condition sur la personne et le dossier
REGLES = {
    "lire-rendezvous": {"accueil": toujours, "medecin": son_patient},
    "lire-dossier": {"medecin": son_patient},
    "prescrire": {"medecin": son_patient},
    "delivrer": {"pharmacien": pas_le_prescripteur},
    "supprimer-dossier": {"admin-dossiers": double_preuve},
    "exporter-dossier": {"medecin": son_patient_et_double_preuve},
}


def autorise(qui: dict, action: str, dossier: dict) -> bool:
    """qui : {"compte": …, "roles": […], "amr": […]}"""
    conditions = REGLES.get(action, {})
    return any(role in qui["roles"] and condition(qui, dossier) for role, condition in conditions.items())
