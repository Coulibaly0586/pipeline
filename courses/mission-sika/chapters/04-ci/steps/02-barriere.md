---
title: La barrière de promotion
points: 70
checks:
  - name: "Le modèle au hasard est entraîné et enregistré, et la barrière le refuse (code 1)"
    run: |-
      v=$(python3 - <<'PY'
      import json, urllib.parse as p, urllib.request as u
      B = "http://127.0.0.1:5020/api/2.0/mlflow/"
      for v in json.load(u.urlopen(B + "model-versions/search?max_results=500&filter=" + p.quote("name='detection-fraude'"))).get("model_versions", []):
          run = json.load(u.urlopen(B + "runs/get?run_id=" + v["run_id"]))["run"]
          if {x["key"]: x["value"] for x in run["data"].get("params", [])}.get("algo") == "hasard":
              print(v["version"]); break
      PY
      ); [ -n "$v" ] || { echo "aucune version entraînée avec --algo hasard"; exit 0; }; docker compose run --rm -T outils python entrainement/promouvoir.py "$v" --evaluation donnees/evaluation.csv --essai > /dev/null 2>&1; echo "v$v code $?"
    expect:
      matches: '^v[0-9]+ code 1$'
  - name: "Le champion n'a jamais été le modèle au hasard"
    run: |-
      r=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['run_id'])"); curl -s "http://127.0.0.1:5020/api/2.0/mlflow/runs/get?run_id=$r" | python3 -c "import json, sys; print({p['key']: p['value'] for p in json.load(sys.stdin)['run']['data']['params']}['algo'])"
    expect:
      matches: '^(boosting|logistique)$'
  - name: "La barrière juge chaque canal (la PR-AUC de ussd et d'application est affichée), et --essai ne modifie aucun alias"
    run: |-
      v=$(python3 - <<'PY'
      import json, urllib.parse as p, urllib.request as u
      B = "http://127.0.0.1:5020/api/2.0/mlflow/"
      champion = json.load(u.urlopen(B + "registered-models/alias?name=detection-fraude&alias=champion"))["model_version"]["version"]
      candidats = []
      for v in json.load(u.urlopen(B + "model-versions/search?max_results=500&filter=" + p.quote("name='detection-fraude'"))).get("model_versions", []):
          d = json.load(u.urlopen(B + "runs/get?run_id=" + v["run_id"]))["run"]["data"]
          if v["version"] != champion and {x["key"]: x["value"] for x in d.get("params", [])}.get("algo") in ("logistique", "boosting"):
              candidats.append(({x["key"]: x["value"] for x in d.get("metrics", [])}.get("pr_auc_validation", 1), v["version"]))
      print(min(candidats)[1] if candidats else "")
      PY
      ); [ -n "$v" ] || { echo "aucune autre version que le champion"; exit 0; }
      champion() { curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"; }
      avant=$(champion); o=$(docker compose run --rm -T outils python entrainement/promouvoir.py "$v" --evaluation donnees/evaluation.csv --essai 2> /dev/null); apres=$(champion)
      echo "$(grep -cE '^ +(ussd|application) +0[.,][0-9]{3}' <<< "$o") canaux | champion $([ "$avant" = "$apres" ] && echo inchangé || echo "déplacé de v$avant à v$apres")"
    expect:
      equals: "2 canaux | champion inchangé"
  - name: "Le workflow GitHub Actions teste à chaque modification, puis entraîne, passe la barrière et recalcule le seuil sur main"
    run: |-
      docker compose run --rm -T --no-deps outils python -c "
      import yaml
      texte = open('.github/workflows/modele.yml').read()
      jobs = yaml.safe_load(texte)['jobs']
      print('pytest' in str(jobs['tester']), jobs['promouvoir'].get('needs') == 'tester', 'promouvoir.py' in texte, 'choisir_seuil.py' in texte, 'secrets.MLFLOW_TRACKING_URI' in texte)" 2> /dev/null
    expect:
      equals: "True True True True True"
hints:
  - "« aucune version entraînée avec --algo hasard » : docker compose run --rm outils python entrainement/entrainer.py --algo hasard."
  - "La barrière accepte le modèle au hasard : ajoute un plancher absolu (une PR-AUC minimale, par exemple 0,25), en plus de la comparaison au champion."
  - "« champion déplacé » : avec --essai, la barrière juge et affiche, mais ne touche à aucun alias ni étiquette."
  - "Aucune ligne par canal : affiche, pour chaque canal, une ligne « <canal> <PR-AUC> » indentée, par exemple « print(f\"  {canal:12} {pr_auc:.4f}\") »."
  - "Le workflow : deux jobs, tester et promouvoir ; promouvoir a needs: tester et ne tourne que sur main ; l'adresse de MLflow vient d'un secret (secrets.MLFLOW_TRACKING_URI)."
---

Écris `entrainement/promouvoir.py`, la barrière :

```bash
docker compose run --rm outils python entrainement/promouvoir.py <version> --evaluation donnees/evaluation.csv
```

| Règle | Attendu |
|---|---|
| Mêmes données | le candidat et le champion (l'alias) sont évalués sur le fichier `--evaluation` |
| Plancher | refusé sous une PR-AUC minimale (le modèle au hasard doit être refusé même sans champion) |
| Face au champion | refusé s'il fait moins bien que le champion (une petite tolérance, 0,005, évite de refuser un modèle identique pour un arrondi) |
| Par canal | la PR-AUC de chaque canal affichée (une ligne indentée par canal : `  ussd  0.6724`) ; refusé si un canal recule de plus de 0,03 |
| Refus | le motif sur la sortie d'erreur, code de sortie 1, **aucun alias modifié** |
| `--essai` | juger sans rien promouvoir : même verdict, même code de sortie, aucun alias modifié (pour une pull request, ou pour regarder avant d'agir) |
| Promotion | l'étiquette `pr_auc_evaluation` posée sur la version, l'ancien champion reçoit l'alias `precedent`, le candidat reçoit `champion` |

Puis mets-la à l'épreuve :

1. entraîne le modèle **au hasard** (`--algo hasard`) : il doit être enregistré dans MLflow… et refusé par la barrière ;
2. présente à la barrière ta version la moins bonne : refusée, et tu lis pourquoi ;
3. présente le champion : « déjà le champion », rien ne bouge.

Enfin, écris `.github/workflows/modele.yml` : un job `tester` (construire l'image d'outillage, lancer pytest) à chaque modification de `donnees/`, `entrainement/` ou `tests/`, et un job `promouvoir` (entraîner, passer la barrière, recalculer le seuil) qui dépend de `tester` et ne tourne que sur `main`. L'adresse de MLflow vient d'un secret, `MLFLOW_TRACKING_URI`. (Le workflow ne tournera pas ici, faute de dépôt GitHub : ce qui compte, c'est qu'il soit juste et commité.)

Commite.
