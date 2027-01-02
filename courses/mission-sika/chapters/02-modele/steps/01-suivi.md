---
title: Un modèle traçable
points: 70
checks:
  - name: "MLflow répond sur 127.0.0.1:5020, et seulement sur 127.0.0.1"
    run: |-
      echo "$(curl -s http://127.0.0.1:5020/health) $(docker compose port mlflow 5000 2> /dev/null)"
    expect:
      equals: "OK 127.0.0.1:5020"
  - name: "entrainement/requirements.txt fige chaque bibliothèque à une version exacte, dont scikit-learn"
    run: |-
      echo "$(grep -vcE '^([A-Za-z0-9_.-]+(\[[a-z,]+\])?==[0-9][0-9A-Za-z.]*|#.*|)$' entrainement/requirements.txt) $(grep -c '^scikit-learn==' entrainement/requirements.txt)"
    expect:
      equals: "0 1"
  - name: "Le registre contient au moins un modèle logistique et un boosting (paramètre algo)"
    run: |-
      python3 - <<'PY'
      import json, urllib.parse as p, urllib.request as u
      B = "http://127.0.0.1:5020/api/2.0/mlflow/"
      vs = json.load(u.urlopen(B + "model-versions/search?max_results=500&filter=" + p.quote("name='detection-fraude'")))
      algos = set()
      for v in vs.get("model_versions", []):
          run = json.load(u.urlopen(B + "runs/get?run_id=" + v["run_id"]))["run"]
          algos.add({x["key"]: x["value"] for x in run["data"].get("params", [])}.get("algo"))
      print(" ".join(sorted(a for a in algos if a)))
      PY
    expect:
      matches: 'boosting.*logistique'
  - name: "Chaque version est traçable : paramètre donnees, métrique pr_auc_validation, étiquette donnees_sha256"
    run: |-
      python3 - <<'PY'
      import json, urllib.parse as p, urllib.request as u
      B = "http://127.0.0.1:5020/api/2.0/mlflow/"
      vs = json.load(u.urlopen(B + "model-versions/search?max_results=500&filter=" + p.quote("name='detection-fraude'"))).get("model_versions", [])
      manque = []
      for v in vs:
          d = json.load(u.urlopen(B + "runs/get?run_id=" + v["run_id"]))["run"]["data"]
          cles = ({"param:" + x["key"] for x in d.get("params", [])} | {"metrique:" + x["key"] for x in d.get("metrics", [])}
                  | {"etiquette:" + x["key"] for x in d.get("tags", [])})
          if not {"param:donnees", "metrique:pr_auc_validation", "etiquette:donnees_sha256"} <= cles:
              manque.append("v" + v["version"])
      print(f"{len(vs)} versions, {len(manque)} incomplètes {' '.join(manque)}".strip())
      PY
    expect:
      matches: '^[1-9][0-9]* versions, 0 incomplètes$'
  - name: "L'entraînement est reproductible : deux courses identiques (algo, graine, données) ont la même PR-AUC"
    run: |-
      python3 - <<'PY'
      import json, urllib.parse as p, urllib.request as u
      from collections import defaultdict
      B = "http://127.0.0.1:5020/api/2.0/mlflow/"
      vs = json.load(u.urlopen(B + "model-versions/search?max_results=500&filter=" + p.quote("name='detection-fraude'"))).get("model_versions", [])
      groupes = defaultdict(set)
      n = defaultdict(int)
      for v in vs:
          d = json.load(u.urlopen(B + "runs/get?run_id=" + v["run_id"]))["run"]["data"]
          pa = {x["key"]: x["value"] for x in d.get("params", [])}
          me = {x["key"]: x["value"] for x in d.get("metrics", [])}
          cle = (pa.get("algo"), pa.get("graine"), pa.get("donnees"))
          groupes[cle].add(round(me.get("pr_auc_validation", -1), 4)); n[cle] += 1
      doubles = [c for c in groupes if n[c] >= 2]
      print("reproductible" if doubles and all(len(groupes[c]) == 1 for c in doubles) else
            ("aucune course entraînée deux fois à l'identique" if not doubles else "deux courses identiques, deux PR-AUC différentes"))
      PY
    expect:
      equals: "reproductible"
  - name: "L'alias champion pointe la meilleure PR-AUC, parmi les versions entraînées sur les mêmes données"
    run: |-
      python3 - <<'PY'
      import json, urllib.parse as p, urllib.request as u
      B = "http://127.0.0.1:5020/api/2.0/mlflow/"
      try:
          champion = json.load(u.urlopen(B + "registered-models/alias?name=detection-fraude&alias=champion"))["model_version"]["version"]
      except Exception:
          print("pas d'alias champion"); raise SystemExit
      vs = json.load(u.urlopen(B + "model-versions/search?max_results=500&filter=" + p.quote("name='detection-fraude'"))).get("model_versions", [])
      infos = {}
      for v in vs:
          d = json.load(u.urlopen(B + "runs/get?run_id=" + v["run_id"]))["run"]["data"]
          infos[v["version"]] = ({x["key"]: x["value"] for x in d.get("params", [])}.get("donnees"),
                                 {x["key"]: x["value"] for x in d.get("metrics", [])}.get("pr_auc_validation", -1))
      donnees, score = infos[champion]
      meilleur = max(s for d, s in infos.values() if d == donnees)
      print(f"champion v{champion} : le meilleur" if round(score, 4) >= round(meilleur, 4) else
            f"champion v{champion} : PR-AUC {score:.4f}, la meilleure est {meilleur:.4f}")
      PY
    expect:
      matches: '^champion v[0-9]+ : le meilleur$'
hints:
  - "« 403 » ou « Invalid Host header » : ajoute 127.0.0.1:5020 et mlflow:5000 à --allowed-hosts de mlflow server."
  - "Le modèle au registre : mlflow.sklearn.log_model(..., registered_model_name=\"detection-fraude\"). Chaque appel crée une nouvelle version."
  - "« aucune course entraînée deux fois » : relance exactement la même commande (même algo, même graine, mêmes données). Même PR-AUC ? C'est la graine qui le garantit : train_test_split et le modèle en ont besoin."
  - "L'alias se pose dans l'interface de MLflow (http://127.0.0.1:5020, page du modèle), ou par l'API : mlflow.MlflowClient().set_registered_model_alias(\"detection-fraude\", \"champion\", \"2\")."
---

Tu as le cours MLOps en tête : cette fois, c'est toi qui écris tout. Voici le **contrat** à respecter : les jalons suivants, et l'équipe, s'appuient dessus.

**Le stockage des essais** : un service `mlflow` dans `compose.yaml` (image `ghcr.io/mlflow/mlflow:v3.19.0`, base SQLite et artefacts dans un volume nommé), publié sur `127.0.0.1:5020`.

**L'outillage** : un service `outils` dans le même `compose.yaml`, construit depuis `entrainement/` (un `Dockerfile` et un `requirements.txt` aux versions exactes : `mlflow-skinny==3.19.0`, `scikit-learn==1.10.0`, `pandas==3.1.2`, `skops==0.16.0`, `pytest==9.2.0`). Il monte `~/sika` dans `/travail`, tourne avec ton UID (pas en root), connaît `MLFLOW_TRACKING_URI`, et ne démarre qu'à la demande (`profiles: [outils]`, lancé par `docker compose run --rm outils …`).

**L'entraînement** : `entrainement/entrainer.py`.

| Élément | Attendu |
|---|---|
| Options | `--donnees` (un ou plusieurs CSV, concaténés ; `donnees/transactions.csv` par défaut), `--algo` (`logistique`, `boosting` ou `hasard`), `--graine` (42 par défaut) |
| Validation | 20 % des données mises de côté, **stratifiées** sur `fraude` (il n'y a que 1,5 % de fraudes : sans stratification, la validation peut en manquer) |
| Modèle | un `Pipeline` scikit-learn : la préparation (mise à l'échelle des nombres, encodage des catégories) voyage avec le modèle |
| MLflow | une course dans l'expérience `detection-fraude`, avec les paramètres `algo`, `graine`, `donnees`, la métrique `pr_auc_validation`, l'étiquette `donnees_sha256` (l'empreinte des fichiers lus) |
| Registre | le modèle enregistré sous `detection-fraude` (format skops, pas pickle) |
| Sortie | la dernière ligne : `modèle detection-fraude version N` |

L'algorithme `hasard` (un `DummyClassifier`) ne sert à rien en production : il servira à vérifier, au jalon 4, que ta barrière refuse un mauvais modèle.

Ensuite :

1. entraîne une **régression logistique** et un **boosting** (graine 42 tous les deux) ;
2. relance **exactement** l'un des deux : même PR-AUC au dix-millième, sinon ton entraînement n'est pas reproductible ;
3. compare les PR-AUC dans l'interface de MLflow, et pose l'alias **`champion`** sur la meilleure version ;
4. commite.

> Le fichier `.env` (avec `UID=` et `GID=`) n'a rien de secret ici, mais il dépend de la machine : ajoute-le à `.gitignore`. Et `mlruns/`, `__pycache__/`, `journal/` non plus n'ont rien à faire dans Git.
