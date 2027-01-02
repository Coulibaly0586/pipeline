---
title: La boucle complète, sans toi
points: 50
checks:
  - name: "La surveillance du lundi, lancée à la main, se termine normalement"
    run: |-
      docker compose exec -T orchestrateur prefect deployment run surveillance-hebdomadaire/lundi --watch 2>&1 | tail -n 1
    expect:
      contains: "Completed"
  - name: "L'alerte de calibration a déclenché le réentraînement, en sous-flux, et il s'est terminé"
    run: |-
      python3 -c "
      import json, urllib.request
      def api(chemin, corps):
          r = urllib.request.Request('http://127.0.0.1:4200/api' + chemin, json.dumps(corps).encode(), {'Content-Type': 'application/json'})
          return json.load(urllib.request.urlopen(r))
      flux = {f['id']: f['name'] for f in api('/flows/filter', {})}
      sous = [r for r in api('/flow_runs/filter', {'flow_runs': {'parent_task_run_id': {'is_null_': False}}}) if flux.get(r['flow_id']) == 'reentrainement']
      print('déclenché' if any(r['state_type'] == 'COMPLETED' for r in sous) else f'{len(sous)} sous-flux reentrainement, aucun terminé')"
    expect:
      equals: "déclenché"
hints:
  - "« NotImplementedError: surveillance_hebdomadaire » : c'est l'exercice de l'étape. Après l'avoir écrit, docker compose restart orchestrateur."
  - "Aucun sous-flux : reentrainement() doit être appelé depuis le flux surveillance_hebdomadaire, pas lancé comme un déploiement à part."
---

**À toi.** Écris le corps de `surveillance_hebdomadaire` dans `orchestration/flux.py` :

- lancer `performance_reelle.py` sur `journal/predictions.jsonl` et le fichier d'issues reçu en paramètre, avec la tâche `executer` ;
- code 0 : renvoyer `"calibration correcte"` ;
- sinon : lancer le flux `reentrainement()`, et renvoyer son résultat.

Puis redémarre l'orchestrateur (le code est monté, pas copié : pas besoin de reconstruire), et lance la surveillance comme si on était lundi :

```bash
cd ~/kori
docker compose restart orchestrateur
docker compose exec -T orchestrateur prefect deployment run surveillance-hebdomadaire/lundi --watch
docker compose logs orchestrateur --tail 30 | grep -E "ALERTE|refusé|promu"
```

Regarde le flux dans l'interface : la tâche de performance, l'alerte de calibration (les issues de la saison sèche), puis le **sous-flux** `reentrainement` : validation, entraînement, barrière. Avec les données d'avant la saison sèche (`prets.csv`, le paramètre par défaut), le candidat ne bat pas le champion : la barrière le refuse, et le flux se termine normalement. C'est le comportement voulu : l'automatisation a fait tout le travail, et **rien n'a changé en production sans raison**.

Pour que le réentraînement serve vraiment, il lui faut des données qui contiennent la saison sèche, et une évaluation sur les clients d'aujourd'hui. C'est le projet final.

> Ce flux referme la boucle de la carte : la surveillance déclenche le réentraînement, qui passe la barrière, qui met à jour le champion, que l'API recharge. Tu es au **niveau 2** de maturité sur ce point : la machine décide **quand** réentraîner, les tests et la barrière décident **si** le modèle change.
