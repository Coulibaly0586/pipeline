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
