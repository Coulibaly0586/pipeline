---
title: La vraie performance, quand les issues arrivent
points: 40
checks:
  - name: "Sur le lot ordinaire, le modèle est bien calibré : défaut annoncé et réel proches"
    run: |-
      docker compose run --rm -T entrainement python entrainement/performance_reelle.py journal/predictions.jsonl donnees/issues_lot_normal.csv > sortie_perf.txt 2>&1; code=$?; tail -n 1 sortie_perf.txt; echo "code $code"; rm -f sortie_perf.txt
    expect:
      equals: "calibration correcte\ncode 0"
  - name: "Sur la saison sèche, l'AUC tient mais la calibration lâche : l'alerte sort, avec le code 1"
    run: |-
      docker compose run --rm -T entrainement python entrainement/performance_reelle.py journal/predictions.jsonl donnees/issues_lot_saison_seche.csv > sortie_perf.txt 2>&1; code=$?; auc=$(sed -n 's/^AUC réelle : //p' sortie_perf.txt); grep -q '^ALERTE : le modèle est mal calibré (+' sortie_perf.txt && [ "$code" = 1 ] && python3 -c "import sys; print('alerte, AUC ' + ('tenue' if float(sys.argv[1]) >= 0.75 else 'effondrée'))" "$auc" || { echo "code $code"; tail -n 2 sortie_perf.txt; }; rm -f sortie_perf.txt
    expect:
      equals: "alerte, AUC tenue"
hints:
  - "« aucun prêt du fichier d'issues dans le journal » : les lots doivent avoir été envoyés à l'API après l'ajout du champ id_pret (python3 envoyer_lot.py donnees/lot_saison_seche.csv)."
  - "L'alerte ne sort pas : l'écart se compare en valeur absolue, abs(reel - annonce) > ECART_MAX, et le code de sortie vient de sys.exit(1)."
---

Tout ce qu'on a surveillé jusqu'ici (les décisions, les entrées) n'était qu'un **signal précoce**. La vraie question reste : le modèle se trompe-t-il ? Chez Kori, la réponse arrive à l'échéance des prêts, des mois plus tard. Ces issues sont maintenant connues pour les deux lots : `donnees/issues_lot_normal.csv` et `donnees/issues_lot_saison_seche.csv` (`id_pret`, `defaut`).

C'est pour ce moment que l'API journalise `id_pret` : on rapproche chaque décision de son issue. `entrainement/performance_reelle.py` :

```python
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
# à toi : si le défaut réel s'écarte de plus de ECART_MAX du défaut annoncé (dans un sens ou dans l'autre),
#         afficher « ALERTE : le modèle est mal calibré (+12.9 points) » et sortir avec le code 1 ;
#         sinon afficher « calibration correcte »
```

```bash
cd ~/kori
docker compose run --rm -T entrainement python entrainement/performance_reelle.py journal/predictions.jsonl donnees/issues_lot_normal.csv
docker compose run --rm -T entrainement python entrainement/performance_reelle.py journal/predictions.jsonl donnees/issues_lot_saison_seche.csv
```

**À toi.** Écris la fin du script : l'alerte de calibration, et son code de sortie.

Puis lis les deux rapports côte à côte. Sur la saison sèche, l'AUC réelle **ne baisse pas** : le modèle classe toujours bien les clients entre eux. Et pourtant, il annonçait environ 24 % de défauts quand il y en a eu 37 %, et deux fois plus de prêts accordés ont fini en défaut. Le modèle n'est pas désordonné, il est **optimiste** : il est mal **calibré**.

C'est la dérive du concept du chapitre précédent, enfin mesurée. Et c'est une leçon : **l'AUC seule ne suffit pas à surveiller un modèle**. Elle juge le classement, pas le niveau de risque. Or c'est le niveau de risque, comparé au seuil, qui décide d'un prêt.

En production, ce script tournerait chaque semaine (au fil des échéances), et son résultat irait dans Prometheus, comme métrique (`kori_auc_reelle`, `kori_ecart_calibration`), avec une alerte. C'est lui qui déclenche le réentraînement du projet final.
