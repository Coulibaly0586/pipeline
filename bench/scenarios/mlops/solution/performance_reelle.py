"""La vraie performance du modèle en production : ses décisions, rapprochées de l'issue des prêts.

    python entrainement/performance_reelle.py journal/predictions.jsonl donnees/issues_lot_normal.csv

Code de sortie 1 si le modèle est mal calibré : le taux de défaut réel s'écarte de plus de
5 points de la probabilité moyenne qu'il annonçait.
"""

import json
import sys

import pandas as pd
from sklearn.metrics import roc_auc_score

ECART_MAX = 0.05

journal = pd.DataFrame([json.loads(l) for l in open(sys.argv[1], encoding="utf-8")])
journal = journal.dropna(subset=["id_pret"]).drop_duplicates("id_pret", keep="last")   # la dernière décision par prêt
issues = pd.read_csv(sys.argv[2])
rapproches = issues.merge(journal[["id_pret", "probabilite_defaut", "decision", "version"]], on="id_pret")
if rapproches.empty:
    sys.exit("aucun prêt du fichier d'issues dans le journal")

auc = roc_auc_score(rapproches["defaut"], rapproches["probabilite_defaut"])
annonce = rapproches["probabilite_defaut"].mean()
reel = rapproches["defaut"].mean()
accordes_en_defaut = int(((rapproches["decision"] == "accord") & (rapproches["defaut"] == 1)).sum())

print(f"{len(rapproches)} prêts rapprochés, modèle v{rapproches['version'].iloc[-1]}")
print(f"AUC réelle : {auc:.3f}")
print(f"défaut : annoncé {100 * annonce:.1f} %, réel {100 * reel:.1f} %")
print(f"prêts accordés puis en défaut : {accordes_en_defaut}")
if abs(reel - annonce) > ECART_MAX:
    print(f"ALERTE : le modèle est mal calibré ({100 * (reel - annonce):+.1f} points)")
    sys.exit(1)
print("calibration correcte")
