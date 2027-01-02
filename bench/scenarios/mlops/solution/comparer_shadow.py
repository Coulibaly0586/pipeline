"""Compare, dans le journal, les décisions du champion et celles du candidat observé en shadow.

    python entrainement/comparer_shadow.py journal/predictions.jsonl
"""

import json
import sys

SEUIL_REFUS = 0.35

lignes = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
observees = [l for l in lignes if "candidat" in l]
if not observees:
    sys.exit("aucune prédiction en shadow dans le journal : l'alias candidat est-il posé, l'API rechargée ?")

# Le dernier candidat observé, et les seules demandes qu'il a notées
version = observees[-1]["candidat"]["version"]
observees = [l for l in observees if l["candidat"]["version"] == version]
refus_champion = [l["decision"] == "refus" for l in observees]
refus_candidat = [l["candidat"]["probabilite_defaut"] >= SEUIL_REFUS for l in observees]
identiques = sum(a == b for a, b in zip(refus_champion, refus_candidat))

n = len(observees)
print(f"candidat v{version} observé sur {n} demandes (champion : v{observees[-1]['version']})")
print(f"décisions identiques : {100 * identiques / n:.1f} %")
print(f"refus : champion {100 * sum(refus_champion) / n:.1f} %, candidat {100 * sum(refus_candidat) / n:.1f} %")
