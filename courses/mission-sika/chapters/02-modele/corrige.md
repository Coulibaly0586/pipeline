## La démarche

D'abord l'environnement (une image aux versions exactes) et le stockage des essais (MLflow), puis l'entraînement selon le contrat, plusieurs algorithmes comparés sur la PR-AUC, un champion désigné. Enfin le seuil : un calcul de coût sur des données jamais vues, sous la contrainte du service client.

## L'environnement et MLflow

`compose.yaml`, à ce stade (l'API et Prometheus s'ajoutent au jalon 3) :

```yaml
services:
  mlflow:
    image: ghcr.io/mlflow/mlflow:v3.19.0
    command: >-
      mlflow server --host 0.0.0.0 --port 5000
      --backend-store-uri sqlite:////mlflow/mlflow.db
      --artifacts-destination /mlflow/artefacts
      --allowed-hosts mlflow:5000,localhost:5020,127.0.0.1:5020
    volumes:
      - mlflow:/mlflow
    ports:
      - "127.0.0.1:5020:5000"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health')"]
      interval: 5s
      retries: 20

  # L'outillage du modèle : lancé à la demande (docker compose run), jamais par « up »
  outils:
    build: ./entrainement
    image: sika-outils
    profiles: [outils]
    user: "${UID:?UID manquant dans .env}:${GID:?GID manquant dans .env}"
    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
      USER: sika     # l'UID de l'hôte n'a pas de nom dans l'image : sans USER, MLflow s'en plaint
    volumes:
      - .:/travail
    depends_on:
      mlflow:
        condition: service_healthy


volumes:
  mlflow:
```

`entrainement/requirements.txt` :

```text
mlflow-skinny==3.19.0
scikit-learn==1.10.0
pandas==3.1.2
skops==0.16.0
pytest==9.2.0
```

`entrainement/Dockerfile` :

```dockerfile
# L'outillage du modèle : entraîner, évaluer, promouvoir, choisir le seuil, mesurer en production.
# Le code et les données ne sont pas dans l'image : on les monte dans /travail.
FROM python:3.12-slim
ENV HOME=/tmp PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 GIT_PYTHON_REFRESH=quiet
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
WORKDIR /travail
```

`.gitignore` :

```text
# Propre à chaque machine, ou produit à l'exécution : rien à faire dans Git
.env
journal/
__pycache__/
donnees/.casse*
```

## L'entraînement

Ce que partagent tous les outils (les colonnes, le nom du modèle, le chargement depuis le registre) va dans un module commun : la barrière, le seuil et les tests s'en serviront.

`entrainement/commun.py` :

```python
"""Ce que partagent les outils du modèle de fraude : les colonnes, le nom du modèle, le registre."""

from __future__ import annotations

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.exceptions import MlflowException

NOM_MODELE = "detection-fraude"
CIBLE = "fraude"
NUMERIQUES = ["heure", "montant_fcfa", "anciennete_compte_jours", "transactions_24h", "ratio_montant_habituel"]
CATEGORIELLES = ["type_transaction", "canal", "ville", "nouveau_beneficiaire"]
ENTREES = NUMERIQUES + CATEGORIELLES


def version_alias(alias: str) -> str | None:
    """La version que pointe un alias du registre, ou None s'il n'existe pas encore."""
    try:
        return mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, alias).version
    except MlflowException:
        return None


def charger(version: str):
    return mlflow.sklearn.load_model(f"models:/{NOM_MODELE}/{version}")


def scores(modele, donnees: pd.DataFrame) -> pd.Series:
    """La probabilité de fraude de chaque transaction."""
    return pd.Series(modele.predict_proba(donnees[ENTREES])[:, 1], index=donnees.index)
```

`entrainement/entrainer.py` :

```python
#!/usr/bin/env python3
"""Entraîne le modèle de détection de fraude de Sika, et l'enregistre dans MLflow.

    python entrainement/entrainer.py --donnees donnees/transactions.csv --algo boosting --graine 42
    python entrainement/entrainer.py --donnees donnees/transactions.csv donnees/campagne_etiquetee.csv

Plusieurs fichiers de données sont concaténés. Enregistre la course dans l'expérience
« detection-fraude » (paramètres, PR-AUC de validation, empreinte des données) et le
modèle dans le registre, sans le promouvoir : c'est le rôle de promouvoir.py.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from commun import CATEGORIELLES, CIBLE, ENTREES, NOM_MODELE, NUMERIQUES


def empreinte(fichiers: list[Path]) -> str:
    """SHA-256 des données, dans l'ordre : les mêmes octets donnent la même empreinte."""
    h = hashlib.sha256()
    for f in fichiers:
        h.update(f.read_bytes())
    return h.hexdigest()


def construire(algo: str, graine: int) -> Pipeline:
    preparation = ColumnTransformer([
        ("numeriques", StandardScaler(), NUMERIQUES),
        ("categorielles", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
    ])
    modeles = {
        "logistique": LogisticRegression(max_iter=1000),
        "boosting": GradientBoostingClassifier(n_estimators=200, max_depth=3, learning_rate=0.1, random_state=graine),
        "hasard": DummyClassifier(strategy="stratified", random_state=graine),   # pour tester la barrière
    }
    return Pipeline([("preparation", preparation), ("modele", modeles[algo])])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--donnees", type=Path, nargs="+", default=[Path("donnees/transactions.csv")])
    parser.add_argument("--algo", choices=["logistique", "boosting", "hasard"], default="boosting")
    parser.add_argument("--graine", type=int, default=42)
    args = parser.parse_args()

    donnees = pd.concat([pd.read_csv(f) for f in args.donnees], ignore_index=True)
    X_train, X_val, y_train, y_val = train_test_split(
        donnees[ENTREES], donnees[CIBLE], test_size=0.2, stratify=donnees[CIBLE], random_state=args.graine)
    pipeline = construire(args.algo, args.graine).fit(X_train, y_train)
    # 1,5 % de fraudes : l'exactitude ne veut rien dire (99 % en ne bloquant rien). La PR-AUC, si.
    pr_auc = round(float(average_precision_score(y_val, pipeline.predict_proba(X_val)[:, 1])), 4)

    mlflow.set_experiment(NOM_MODELE)
    with mlflow.start_run(run_name=f"{args.algo}-{args.graine}"):
        mlflow.log_params({"algo": args.algo, "graine": args.graine,
                           "donnees": ",".join(str(f) for f in args.donnees), "lignes": len(donnees)})
        mlflow.log_metric("pr_auc_validation", pr_auc)
        mlflow.set_tag("donnees_sha256", empreinte(args.donnees))
        info = mlflow.sklearn.log_model(
            pipeline, name="modele", registered_model_name=NOM_MODELE, input_example=X_train.head(3),
            skops_trusted_types=["sklearn.tree._tree.Tree"])
    print(f"pr_auc_validation {pr_auc}")
    print(f"modèle {NOM_MODELE} version {info.registered_model_version}")


if __name__ == "__main__":
    main()
```

```bash
cd ~/sika
printf 'UID=%s\nGID=%s\n' "$(id -u)" "$(id -g)" > .env
docker compose up -d --wait mlflow
outil() { docker compose run --rm -T outils "$@"; }
outil python entrainement/entrainer.py --algo logistique    # pr_auc_validation 0.6499, version 1
outil python entrainement/entrainer.py --algo boosting      # pr_auc_validation 0.5841, version 2
outil python entrainement/entrainer.py --algo logistique    # la même course : 0.6499, version 3
# La logistique gagne : l'alias champion sur la version 1
curl -s -X POST -H 'Content-Type: application/json' \
  -d '{"name": "detection-fraude", "alias": "champion", "version": "1"}' \
  http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias
git add -A && git commit -m "Entraînement suivi dans MLflow"
```

Le boosting perd : sur ces données, les fraudes « classiques » se reconnaissent à des signaux presque additifs (montant inhabituel, rafale de transactions, nouveau bénéficiaire), ce qu'une régression logistique capte très bien. Ce ne sera plus vrai au jalon 5.

## Le seuil

`entrainement/choisir_seuil.py` :

```python
#!/usr/bin/env python3
"""Choisit le seuil de blocage du champion sur le coût des erreurs, et l'écrit dans decision.yaml.

    python entrainement/choisir_seuil.py --evaluation donnees/evaluation.csv

Une fraude laissée passer coûte son montant ; une transaction honnête bloquée coûte
--cout-blocage (l'appel au service client, le client qui risque de partir). Le seuil
retenu minimise le coût total sur les données d'évaluation, parmi ceux qui ne bloquent
pas plus de --blocage-max des transactions : ce que le service client peut absorber.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from commun import CIBLE, charger, scores, version_alias


def cout(donnees: pd.DataFrame, s: pd.Series, seuil: float, cout_blocage: int) -> int:
    bloquees = s >= seuil
    fraudes = donnees[CIBLE] == 1
    return int(donnees.loc[fraudes & ~bloquees, "montant_fcfa"].sum() + cout_blocage * (~fraudes & bloquees).sum())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--evaluation", default="donnees/evaluation.csv")
    parser.add_argument("--cout-blocage", type=int, default=5000)
    parser.add_argument("--blocage-max", type=float, default=0.05)
    parser.add_argument("--sortie", type=Path, default=Path("decision.yaml"))
    args = parser.parse_args()

    version = version_alias("champion")
    donnees = pd.read_csv(args.evaluation)
    s = scores(charger(version), donnees)
    couts = {round(x / 100, 2): cout(donnees, s, x / 100, args.cout_blocage) for x in range(1, 100)
             if (s >= x / 100).mean() <= args.blocage_max}
    seuil = min(couts, key=couts.get)
    cout_0_5 = cout(donnees, s, 0.5, args.cout_blocage)      # le seuil qu'on garde sans réfléchir
    fraudes = donnees[CIBLE] == 1
    rappel = float((s[fraudes] >= seuil).mean())
    taux_blocage = float((s >= seuil).mean())

    args.sortie.write_text(
        "# Le seuil de blocage, choisi sur le coût des erreurs par entrainement/choisir_seuil.py\n"
        + yaml.safe_dump({"modele_version": int(version), "evaluation": args.evaluation, "seuil": seuil, "cout_blocage_fcfa": args.cout_blocage,
                          "blocage_max": args.blocage_max,
                          "cout_fcfa": couts[seuil], "cout_seuil_0_5_fcfa": cout_0_5,
                          "rappel": round(rappel, 3), "taux_blocage": round(taux_blocage, 4)},
                         sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"seuil {seuil} : coût {couts[seuil]} FCFA (au seuil 0.5 : {cout_0_5} FCFA) | "
          f"rappel {rappel:.2f} | blocages {100 * taux_blocage:.1f} %")


if __name__ == "__main__":
    main()
```

```bash
outil python entrainement/choisir_seuil.py
# seuil 0.13 : coût 1458200 FCFA (au seuil 0.5 : 1779900 FCFA) | rappel 0.64 | blocages 1.5 %
git add -A && git commit -m "Seuil choisi sur le coût des erreurs"
```

Au seuil 0,5, le modèle n'arrête que 52 % des fraudes. À 0,13, il en arrête 64 % en bloquant 1,5 % des transactions, et l'erreur coûte 320 000 F CFA de moins sur 8 000 transactions.

## Les erreurs fréquentes

- **Une validation non stratifiée.** Avec 1,5 % de fraudes, 20 % des données peuvent en contenir trop peu : la PR-AUC de validation varie d'un essai à l'autre.
- **Pas de graine partout.** `train_test_split` et le modèle en ont besoin, sinon deux courses identiques donnent deux PR-AUC.
- **Un numéro de version dans le code.** Le champion se charge par son alias (`models:/detection-fraude@champion`).
- **Le seuil à 0,5, ou au meilleur F1.** Ni l'un ni l'autre ne parle de F CFA, ni de la capacité du service client.
- **Un seuil calculé sur les données d'entraînement.** Le modèle y est trop sûr de lui : le seuil serait faux en production.
