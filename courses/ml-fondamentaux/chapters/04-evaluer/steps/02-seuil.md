---
title: Le seuil qui coûte le moins cher
points: 40
checks:
  - name: "seuil.py trouve le seuil de moindre coût : 0,30"
    run: |-
      ./py seuil.py | grep '^meilleur seuil'
    expect:
      equals: "meilleur seuil : 0.30"
  - name: "decision.yaml retient ce seuil, et le coût des deux erreurs"
    run: |-
      ./py -c "import yaml; d = yaml.safe_load(open('decision.yaml')); print(d['seuil'], d['cout_defaut_manque'], d['cout_bon_client_refuse'])"
    expect:
      equals: "0.3 300000 80000"
hints:
  - "meilleur seuil à 0.50 : vérifie que le coût compte les défauts manqués (fn) au prix de COUT_DEFAUT, et les bons clients refusés (fp) au prix de COUT_REFUS."
  - "« KeyError: 'seuil' » : les clés de decision.yaml sont seuil, cout_defaut_manque et cout_bon_client_refuse."
---

Le même modèle, essayé à plusieurs seuils. Pour chacun, `seuil.py` compte les erreurs du jeu de test, et leur coût.

```python
"""Le seuil qui coûte le moins cher à Kori."""
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix

from commun import CIBLE, VARIABLES, charger, construire

COUT_DEFAUT = 300_000        # un prêt accordé qui n'est pas remboursé : la somme perdue, en moyenne
COUT_REFUS = 80_000          # un bon client refusé : les intérêts qu'il aurait payés, et un client parti

entrainement, test = charger()
pipeline = construire(LogisticRegression(max_iter=1000)).fit(entrainement[VARIABLES], entrainement[CIBLE])
proba = pipeline.predict_proba(test[VARIABLES])[:, 1]

couts = {}
for seuil in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60]:
    refuse = (proba >= seuil).astype(int)
    vn, fp, fn, vp = confusion_matrix(test[CIBLE], refuse).ravel()
    couts[seuil] = fn * COUT_DEFAUT + fp * COUT_REFUS
    print(f"seuil {seuil:.2f} : {refuse.mean():5.1%} refusés, {fn:3} défauts manqués, {fp:3} bons clients refusés,"
          f" coût {couts[seuil]:>12,} F CFA")
meilleur = min(couts, key=couts.get)
print(f"meilleur seuil : {meilleur:.2f}")
print(f"gain face au seuil 0.5 : {couts[0.50] - couts[meilleur]:,} F CFA")
```

```bash
cd ~/ml-bases
./py seuil.py
```

Au seuil de 0,5, Kori perd 43,5 millions de F CFA sur 1 000 prêts, presque tout en défauts manqués. À 0,30, elle refuse 20 % des demandes et le coût tombe à 29,8 millions : 13,8 millions d'économie, **avec le même modèle**. Plus bas encore, on refuse trop de bons clients, et le coût remonte.

**À toi.** Consigne la décision dans `decision.yaml`, pour que la direction, et les prochains scripts, la retrouvent :

```yaml
seuil: 0.3                      # on refuse à partir de 30 % de risque de défaut
cout_defaut_manque: 300000      # F CFA
cout_bon_client_refuse: 80000   # F CFA
justification: à toi, en une phrase
```

Ces coûts sont des estimations de la direction : s'ils changent, le seuil doit être recalculé.
