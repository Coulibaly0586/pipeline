"""Un premier modèle, comparé à une référence qui ne réfléchit pas."""
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score, roc_auc_score

from commun import CIBLE, VARIABLES, charger, construire

entrainement, test = charger()
print(f"entraînement : {len(entrainement)} prêts, test : {len(test)} prêts")

for nom, modele in [("référence", DummyClassifier(strategy="most_frequent")),
                    ("logistique", LogisticRegression(max_iter=1000))]:
    pipeline = construire(modele).fit(entrainement[VARIABLES], entrainement[CIBLE])
    proba = pipeline.predict_proba(test[VARIABLES])[:, 1]      # probabilité de défaut
    prediction = (proba >= 0.5).astype(int)                     # 1 = « ce prêt finira en défaut »
    vn, fp, fn, vp = confusion_matrix(test[CIBLE], prediction).ravel()
    print(f"\n{nom}")
    print(f"  matrice de confusion : {vp} défauts repérés, {fn} manqués, {fp} fausses alertes, {vn} bons clients reconnus")
    print(f"  exactitude {accuracy_score(test[CIBLE], prediction):.3f}"
          f"  précision {precision_score(test[CIBLE], prediction, zero_division=0):.3f}"
          f"  rappel {recall_score(test[CIBLE], prediction):.3f}"
          f"  AUC {roc_auc_score(test[CIBLE], proba):.3f}")
