---
title: Valider, puis un pipeline avec dvc.yaml
points: 50
checks:
  - name: "valider.py accepte prets.csv, et refuse un export cassé en listant toutes ses erreurs (code 1)"
    run: |-
      python3 -c "
      import csv
      lignes = list(csv.reader(open('donnees/prets.csv', encoding='utf-8')))
      lignes[5][1] = '12'; lignes[9][3] = 'Peche'; lignes[20][6] = '0'
      csv.writer(open('export_casse.csv', 'w', newline='', encoding='utf-8')).writerows(lignes)"
      bon=$(docker compose run --rm -T --no-deps entrainement python entrainement/valider.py donnees/prets.csv 2> /dev/null | tail -n 1)
      docker compose run --rm -T --no-deps entrainement python entrainement/valider.py export_casse.csv > sortie_validation.txt 2> /dev/null; code=$?
      erreurs=$(grep -cE '^ *(age|secteur_activite|duree_mois) ' sortie_validation.txt); rm -f export_casse.csv sortie_validation.txt
      echo "$bon | code $code | $erreurs erreurs"
    expect:
      equals: "donnees/prets.csv : conforme | code 1 | 3 erreurs"
  - name: "Le schéma refuse un revenu au-delà de 5 000 000 F CFA (deux zéros de trop)"
    run: |-
      python3 -c "
      import csv
      lignes = list(csv.reader(open('donnees/prets.csv', encoding='utf-8')))
      lignes[7][4] = '11800000'
      csv.writer(open('export_revenu.csv', 'w', newline='', encoding='utf-8')).writerows(lignes)"
      docker compose run --rm -T --no-deps entrainement python entrainement/valider.py export_revenu.csv 2> /dev/null | grep -cE '^ *revenu_mensuel_fcfa .*11800000'; rm -f export_revenu.csv
    expect:
      equals: "1"
  - name: "dvc.lock garde les deux étapes, et le pipeline est à jour : rien à relancer"
    run: |-
      n=$(grep -cE '^  (valider|entrainer):$' dvc.lock 2> /dev/null); s=$(docker compose run --rm -T entrainement dvc status 2> /dev/null | tail -n 1); echo "$n étapes | $s"
    expect:
      equals: "2 étapes | Data and pipelines are up to date."
hints:
  - "Une seule erreur listée : SCHEMA.validate(..., lazy=True) rassemble toutes les erreurs avant de lever SchemaErrors."
  - "Le revenu passe : pa.Check.in_range(1, 5_000_000) fixe un plancher et un plafond."
  - "dvc.lock absent : lance dvc repro (avec MLflow démarré : l'entraînement enregistre le modèle)."
  - "« changed deps » dans dvc status : une entrée a changé depuis le dernier dvc repro ; relance-le."
---

Écris le schéma des prêts dans `entrainement/valider.py` :

```python
"""Valide un fichier de prêts avant l'entraînement : un schéma, et toutes les erreurs d'un coup.

    python entrainement/valider.py donnees/prets.csv
"""

import sys

import pandas as pd
import pandera.pandas as pa
from pandera.errors import SchemaErrors

SECTEURS = ["Commerce", "Agriculture", "Artisanat", "Transport", "Restauration", "Élevage"]

SCHEMA = pa.DataFrameSchema(
    {
        "id_pret": pa.Column(str, unique=True),
        "age": pa.Column(int, pa.Check.in_range(18, 75)),
        "ville": pa.Column(str, pa.Check.str_length(1, 40)),
        "secteur_activite": pa.Column(str, pa.Check.isin(SECTEURS)),
        "revenu_mensuel_fcfa": pa.Column(int, pa.Check.gt(0)),     # à toi : refuser aussi plus de 5 000 000
        "montant_pret_fcfa": pa.Column(int, pa.Check.in_range(1, 5_000_000)),
        "duree_mois": pa.Column(int, pa.Check.in_range(1, 60)),
        "prets_anterieurs": pa.Column(int, pa.Check.ge(0)),
        "groupe_solidaire": pa.Column(str, pa.Check.isin(["Oui", "Non"])),
        "defaut": pa.Column(int, pa.Check.isin([0, 1])),
    },
    # Une règle sur tout le fichier : un taux de défaut hors de 5-40 % trahit un export raté
    checks=pa.Check(lambda d: 0.05 <= d["defaut"].mean() <= 0.40, error="taux de défaut hors de 5 % à 40 %"),
    strict=True,        # aucune colonne en trop, aucune en moins
)

fichier = sys.argv[1]
try:
    SCHEMA.validate(pd.read_csv(fichier), lazy=True)   # lazy : toutes les erreurs, pas seulement la première
except SchemaErrors as erreurs:
    print(f"{fichier} : refusé")
    print(erreurs.failure_cases[["column", "check", "failure_case"]].head(10).to_string(index=False))
    sys.exit(1)
print(f"{fichier} : conforme")
```

```bash
cd ~/kori
docker compose run --rm -T --no-deps entrainement python entrainement/valider.py donnees/prets.csv
```

**À toi.** Un revenu mensuel de 11 800 000 F CFA chez un client de microfinance est une faute de saisie (deux zéros de trop). Plafonne le revenu à 5 000 000 F CFA dans le schéma.

Puis décris le pipeline dans `dvc.yaml`, à la racine du projet :

```yaml
# Le pipeline des données au modèle : dvc repro ne relance que ce qui a changé
stages:
  valider:
    cmd: python entrainement/valider.py donnees/prets.csv > validation.txt
    deps:
      - entrainement/valider.py
      - donnees/prets.csv
    outs:
      - validation.txt:
          cache: false
  entrainer:
    cmd: python entrainement/entrainer.py --donnees donnees/prets.csv --algo boosting --sortie modeles/pipeline
    deps:
      - validation.txt
      - entrainement/entrainer.py
      - donnees/prets.csv
    outs:
      - modeles/pipeline/modele.joblib
    metrics:
      - modeles/pipeline/metriques.json:
          cache: false
```

```bash
alias dvc='docker compose run --rm -T entrainement dvc'
dvc repro                # valide, puis entraîne (un nouveau run dans MLflow)
dvc repro                # rien n'a changé : les deux étapes sont sautées
dvc dag                  # le graphe des étapes
cat dvc.lock             # l'empreinte de chaque entrée et sortie
dvc push                 # le modèle produit part aussi dans le stockage
git add dvc.yaml dvc.lock entrainement/valider.py && git commit -m "Pipeline de données"
```

Change une seule ligne de commentaire dans `entrainement/entrainer.py`, puis relance `dvc repro` : la validation est sautée (ses entrées n'ont pas bougé), l'entraînement est relancé. DVC compare des **empreintes**, pas des dates : il ne relance jamais pour rien, et n'oublie jamais une étape. Après chaque `dvc repro` qui produit un nouveau modèle, `dvc push` : sinon, un collègue qui fait `dvc pull` sur ce commit ne trouverait pas le modèle. `dvc status --cloud` dit ce qui n'est pas encore parti.

Le pipeline écrit son modèle dans `modeles/pipeline/`, à part de celui de `ci.sh` : DVC surveille ses sorties, et signalerait comme « modifié » un fichier qu'un autre outil réécrit.

> Pourquoi `validation.txt` ? C'est la sortie de l'étape `valider`, et une entrée de l'étape `entrainer` : c'est ce qui les enchaîne. Si la validation échoue, `dvc repro` s'arrête, et l'entraînement ne part pas sur des données fausses.
