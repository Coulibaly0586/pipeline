---
title: Écrire les règles Semgrep et trouver les failles
points: 40
checks:
  - name: "Les trois règles sont valides"
    run: |-
      source ./outils.sh && semgrep scan --validate --config semgrep/regles.yml --metrics=off --quiet
  - name: "Le rapport d'origine trouve les trois failles"
    run: |-
      python3 -c "import json; print(' '.join(sorted(r['check_id'].split('.')[-1] for r in json.load(open('rapports/sast-avant.json'))['results'])))"
    expect:
      equals: "vigie-injection-sql vigie-subprocess-shell vigie-yaml-load"
hints:
  - "--metrics=off : Semgrep n'envoie aucune statistique d'usage."
  - "Indentation YAML : deux espaces, jamais de tabulation."
---

Crée `semgrep/regles.yml` :

```yaml
rules:
  - id: vigie-injection-sql
    languages: [python]
    severity: ERROR
    message: "Requête SQL construite avec une f-string : injection SQL possible. Passe les valeurs en paramètres (?)."
    pattern-either:
      - pattern: $DB.execute(f"...", ...)
      - pattern: |
          $REQ = f"..."
          ...
          $DB.execute($REQ, ...)
  - id: vigie-subprocess-shell
    languages: [python]
    severity: ERROR
    message: "subprocess avec shell=True : injection de commande possible. Passe une liste d'arguments."
    pattern: subprocess.$FONCTION(..., shell=True, ...)
  - id: vigie-yaml-load
    languages: [python]
    severity: ERROR
    message: "yaml.load sans chargeur sûr peut exécuter du code à l'import. Utilise yaml.safe_load."
    patterns:
      - pattern: yaml.load(...)
      - pattern-not: yaml.load(..., Loader=yaml.SafeLoader)
```

```bash
cd ~/vigie
mkdir -p semgrep && nano semgrep/regles.yml
source ./outils.sh
semgrep scan --config semgrep/regles.yml --metrics=off app.py
semgrep scan --config semgrep/regles.yml --metrics=off --json --output rapports/sast-avant.json app.py
```

Chaque résultat pointe la ligne exacte, avec ton message. Lis les trois fonctions concernées dans `app.py`.
