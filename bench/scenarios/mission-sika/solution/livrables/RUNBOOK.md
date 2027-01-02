# Runbook : la détection de fraude de Sika

Tout se lance depuis `~/sika`. `outil` est un raccourci :

```bash
outil() { docker compose run --rm -T outils "$@"; }
```

## Démarrer

```bash
docker compose up -d --build --wait         # MLflow, l'API, Prometheus
curl -s http://127.0.0.1:5020/health         # OK
curl -s http://127.0.0.1:8020/sante          # la version servie et le seuil
```

Prometheus : http://127.0.0.1:9097 (la cible sika-api doit être « up »). Chaque décision est dans `journal/decisions.jsonl`.

## Réentraîner

Quand de nouvelles transactions étiquetées arrivent (`donnees/nouvelles.csv`, empreinte ajoutée à `donnees/SHA256SUMS`) :

```bash
outil python entrainement/entrainer.py --algo boosting --donnees donnees/transactions.csv donnees/nouvelles.csv
outil python entrainement/entrainer.py --algo logistique --donnees donnees/transactions.csv donnees/nouvelles.csv
outil python entrainement/promouvoir.py <version> --evaluation donnees/evaluation_recente.csv   # chaque candidat
outil python entrainement/choisir_seuil.py --evaluation donnees/evaluation_recente.csv          # si un candidat est promu
curl -s -X POST http://127.0.0.1:8020/recharger
git add decision.yaml donnees && git commit -m "Nouveau champion vN, seuil recalculé"
```

Toujours évaluer sur les transactions les plus récentes. Si la barrière refuse : ne pas forcer, lire le motif.

## Revenir en arrière

```bash
# 1. l'alias champion sur la version precedent (MLflow, page du modèle, ou :)
p=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=precedent' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])")
curl -s -X POST -H 'Content-Type: application/json' -d "{\"name\": \"detection-fraude\", \"alias\": \"champion\", \"version\": \"$p\"}" http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias
# 2. le seuil de cette version : le decision.yaml du commit d'avant
git log --oneline -- decision.yaml
git checkout <commit> -- decision.yaml
# 3. recharger, et vérifier
curl -s -X POST http://127.0.0.1:8020/recharger
curl -s http://127.0.0.1:8020/sante          # version = precedent, seuil = celui du commit
```

## Surveiller

- **Alerte Prometheus `TauxDeBlocageAnormal`** (plus de 5 % de transactions bloquées sur 10 minutes) : attaque en cours, ou modèle qui déraille. Regarder `/sante` (version servie), le journal (quelles transactions sont bloquées), prévenir l'équipe fraude. Si un changement de modèle vient d'avoir lieu : revenir en arrière.
- **Le rappel**, dès que l'équipe fraude envoie les issues d'un lot :

```bash
outil python entrainement/performance_reelle.py --issues donnees/issues_<lot>.csv
```

  Code 1 et `ALERTE` : le modèle arrête moins de 45 % des fraudes. Demander à l'équipe fraude des transactions récentes étiquetées, puis réentraîner (ci-dessus).
