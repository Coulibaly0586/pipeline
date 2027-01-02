---
title: Suivre les essais, choisir un champion
points: 50
checks:
  - name: "L'expérience risque-credit contient des entraînements terminés avec au moins deux algorithmes"
    run: |-
      python3 -c "
      import json, urllib.request as u
      M = 'http://127.0.0.1:5010/api/2.0/mlflow'
      e = json.load(u.urlopen(M + '/experiments/get-by-name?experiment_name=risque-credit'))['experiment']['experiment_id']
      q = u.Request(M + '/runs/search', json.dumps({'experiment_ids': [e], 'filter': \"attributes.status = 'FINISHED'\", 'max_results': 1000}).encode(), {'Content-Type': 'application/json'})
      runs = json.load(u.urlopen(q)).get('runs', [])
      print(len({p['value'] for r in runs for p in r['data'].get('params', []) if p['key'] == 'algo'}))"
    expect:
      gt: 1
  - name: "Chaque entraînement porte l'empreinte SHA-256 de ses données (étiquette donnees_sha256)"
    run: |-
      python3 -c "
      import hashlib, json, urllib.request as u
      M = 'http://127.0.0.1:5010/api/2.0/mlflow'
      e = json.load(u.urlopen(M + '/experiments/get-by-name?experiment_name=risque-credit'))['experiment']['experiment_id']
      q = u.Request(M + '/runs/search', json.dumps({'experiment_ids': [e], 'filter': \"attributes.status = 'FINISHED'\", 'max_results': 1000}).encode(), {'Content-Type': 'application/json'})
      runs = json.load(u.urlopen(q)).get('runs', [])
      faux = 0
      for r in runs:
          params = {p['key']: p['value'] for p in r['data'].get('params', [])}
          tags = {t['key']: t['value'] for t in r['data'].get('tags', [])}
          faux += tags.get('donnees_sha256') != hashlib.sha256(open(params['donnees'], 'rb').read()).hexdigest()
      print(len(runs), 'runs,', faux, 'sans la bonne empreinte')"
    expect:
      matches: '^[1-9][0-9]* runs, 0 sans la bonne empreinte$'
  - name: "Le registre contient au moins deux versions du modèle risque-credit"
    run: |-
      curl -s -G http://127.0.0.1:5010/api/2.0/mlflow/model-versions/search --data-urlencode "filter=name='risque-credit'" | python3 -c "import json, sys; print(len(json.load(sys.stdin).get('model_versions', [])))"
    expect:
      gt: 1
  - name: "L'alias champion pointe la version à la meilleure AUC, parmi celles entraînées sur les mêmes données"
    run: |-
      python3 -c "
      import json, urllib.request as u
      M = 'http://127.0.0.1:5010/api/2.0/mlflow'
      def run(i): return json.load(u.urlopen(M + '/runs/get?run_id=' + i))['run']
      def auc(r): return {m['key']: m['value'] for m in r['data'].get('metrics', [])}.get('auc_validation', 0)
      def donnees(r): return {p['key']: p['value'] for p in r['data'].get('params', [])}.get('donnees')
      champion = run(json.load(u.urlopen(M + '/registered-models/alias?name=risque-credit&alias=champion'))['model_version']['run_id'])
      versions = json.load(u.urlopen(M + '/model-versions/search?filter=' + u.quote(\"name='risque-credit'\")))['model_versions']
      rivaux = [run(v['run_id']) for v in versions]
      meilleure = max(auc(r) for r in rivaux if donnees(r) == donnees(champion))
      print('le meilleur' if auc(champion) >= meilleure else 'AUC %s, la meilleure est %s' % (auc(champion), meilleure))"
    expect:
      equals: "le meilleur"
hints:
  - "« RESOURCE_DOES_NOT_EXIST » pour l'alias : l'alias champion n'est pas encore posé (dernier bloc de l'étape)."
  - "Un run resté RUNNING ou FAILED (script interrompu) ne compte pas : relance l'entraînement."
  - "Le numéro de version à passer à set_registered_model_alias est celui de la liste, pas l'AUC."
---

Ajoute le suivi MLflow à `entrainement/entrainer.py` : ajoute `import os` en haut, avec les autres imports, puis ce bloc **à la fin de `main()`**. Il ne s'active que si `MLFLOW_TRACKING_URI` est défini : lancé seul, le script garde le comportement du chapitre 1.

```python
    if os.environ.get("MLFLOW_TRACKING_URI"):
        import mlflow
        import mlflow.sklearn

        mlflow.set_experiment(NOM_MODELE)
        with mlflow.start_run(run_name=f"{args.algo}-{args.graine}"):
            mlflow.log_params({"algo": args.algo, "graine": args.graine, "donnees": str(args.donnees)})
            mlflow.log_metric("auc_validation", metriques["auc_validation"])
            mlflow.set_tag("donnees_sha256", metriques["donnees_sha256"])
            # skops (et non pickle) : le fichier ne peut pas exécuter de code au chargement. Les arbres
            # sont refusés par défaut ; on les déclare de confiance, puisque c'est nous qui les produisons.
            info = mlflow.sklearn.log_model(
                pipeline, name="modele", registered_model_name=NOM_MODELE, input_example=X_train.head(3),
                skops_trusted_types=["sklearn.tree._tree.Tree"])
        print(f"modèle {NOM_MODELE} version {info.registered_model_version}")
```

Entraîne deux modèles concurrents : une régression logistique et un *gradient boosting*.

```bash
cd ~/kori
docker compose run --rm entrainement python entrainement/entrainer.py --algo logistique
docker compose run --rm entrainement python entrainement/entrainer.py --algo boosting
```

Compare-les. Dans l'interface web (par le tunnel SSH, voir la théorie), ou depuis le terminal :

```bash
docker compose run --rm -T entrainement python -c "
import mlflow
client = mlflow.MlflowClient()
for v in client.search_model_versions(\"name='risque-credit'\"):
    run = client.get_run(v.run_id)
    print('version', v.version, run.data.params['algo'], run.data.metrics['auc_validation'])
"
```

Les deux ont été entraînés sur les mêmes données, avec la même graine : la comparaison est honnête. Pose l'alias `champion` sur la version qui a la meilleure AUC (remplace `N` par son numéro) :

```bash
docker compose run --rm -T entrainement python -c "
import mlflow
mlflow.MlflowClient().set_registered_model_alias('risque-credit', 'champion', 'N')
"
```

> Le run garde tout : les paramètres, la métrique, l'empreinte, et le modèle lui-même. Dans six mois, « pourquoi ce modèle ? » aura une réponse.
