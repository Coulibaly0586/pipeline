---
title: La sécurité du pipeline
points: 30
checks:
  - name: "Toutes les actions sont épinglées par SHA"
    run: |-
      f=~/memo-obs-ci/.github/workflows/ci.yml; total=$(grep -cE '^\s*(- )?uses: [^.]' "$f"); epinglees=$(grep -cE '^\s*(- )?uses: [^@]+@[0-9a-f]{40}( |$)' "$f"); echo "$epinglees/$total"
    expect:
      matches: "^([1-9][0-9]*)/\\1$"
  - name: "Le jeton ne peut que lire le dépôt par défaut, et seul le job image écrit dans le registre"
    run: |-
      python3 -c "import yaml,os; w=yaml.safe_load(open(os.path.expanduser('~/memo-obs-ci/.github/workflows/ci.yml'))); ecrivains=sorted(n for n, d in w['jobs'].items() if 'write' in str(d.get('permissions', ''))); print(w.get('permissions'), ecrivains)"
    expect:
      equals: "{'contents': 'read'} ['image']"
  - name: "Dependabot surveille les actions et le Dockerfile"
    run: |-
      grep -cE 'package-ecosystem: "?(github-actions|docker)"?' ~/memo-obs-ci/.github/dependabot.yml
    expect:
      equals: "2"
  - name: "Trivy bloque une faille critique corrigeable avant la publication"
    run: |-
      grep -c -e 'aquasecurity/trivy-action@' -e 'exit-code: "1"' -e 'ignore-unfixed: true' ~/memo-obs-ci/.github/workflows/ci.yml
    expect:
      equals: "3"
hints:
  - "Un SHA de 40 caractères, avec la version en commentaire : uses: actions/checkout@<sha> # v7.0.1 (chapitre 4)."
  - "permissions: contents: read en tête du fichier, puis packages: write dans le seul job image."
  - "Trivy après la construction, avant la publication : severity CRITICAL, exit-code \"1\", ignore-unfixed: true."
---

**Ce qui est attendu :**

- chaque action tierce **épinglée par son SHA** ;
- un jeton en **lecture seule** par défaut (`contents: read`), et le droit d'écrire dans le registre pour le seul job `image` ;
- un **Dependabot** qui surveille les actions GitHub et le Dockerfile ;
- un scan **Trivy** qui fait échouer le pipeline sur une faille critique qui a un correctif.
