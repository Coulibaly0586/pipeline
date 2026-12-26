---
title: L'intégration continue
points: 40
checks:
  - name: "Le workflow passe actionlint (syntaxe, expressions, actions)"
    run: |-
      cd ~/memo-obs-ci && docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false && echo "actionlint ok"
    expect:
      equals: "actionlint ok"
  - name: "Il se déclenche sur main, sur les tags v* et sur les pull requests"
    run: |-
      python3 -c "import yaml,os; w=yaml.safe_load(open(os.path.expanduser('~/memo-obs-ci/.github/workflows/ci.yml'))); on=w.get('on', w.get(True)); p=on.get('push') or {}; print('main' in (p.get('branches') or []), 'v*' in (p.get('tags') or []), 'pull_request' in on)"
    expect:
      equals: "True True True"
  - name: "Un job lint passe ruff, un job test démarre le service et interroge /sante et /metrics"
    run: |-
      python3 -c "import yaml,os; j=yaml.safe_load(open(os.path.expanduser('~/memo-obs-ci/.github/workflows/ci.yml')))['jobs']; txt=lambda n: yaml.safe_dump(j.get(n, {})); print('ruff' in txt('lint'), '/sante' in txt('test') and '/metrics' in txt('test'))"
    expect:
      equals: "True True"
  - name: "Un nouveau push annule le run encore en cours sur la même branche"
    run: |-
      python3 -c "import yaml,os; c=yaml.safe_load(open(os.path.expanduser('~/memo-obs-ci/.github/workflows/ci.yml'))).get('concurrency') or {}; print(isinstance(c, dict) and c.get('cancel-in-progress') is True and 'github.ref' in str(c.get('group')))"
    expect:
      equals: "True"
  - name: "Chaque job a une durée maximale (timeout-minutes)"
    run: |-
      python3 -c "import yaml,os; j=yaml.safe_load(open(os.path.expanduser('~/memo-obs-ci/.github/workflows/ci.yml')))['jobs']; print(sorted(n for n, d in j.items() if 'timeout-minutes' not in d) or 'tous')"
    expect:
      equals: "tous"
hints:
  - "concurrency: un groupe qui contient github.ref, et cancel-in-progress: true."
  - "Le test de démarrage : lancer python3 memo.py en arrière-plan (&), attendre un peu, puis curl --fail sur les deux routes."
  - "ruff s'installe avec pip (une version fixe : pip install ruff==…)."
---

**Ce qui est attendu**, dans `~/memo-obs-ci/.github/workflows/ci.yml` :

- un pipeline déclenché par les push sur `main`, les tags `v*` et les pull requests ;
- un job **`lint`** qui passe `ruff` sur le code ;
- un job **`test`** qui démarre le service et vérifie `/sante` et `/metrics` (le job échoue si l'un des deux ne répond pas) ;
- un nouveau push qui **annule** le run précédent encore en cours sur la même branche ;
- une durée maximale sur **chaque** job.
