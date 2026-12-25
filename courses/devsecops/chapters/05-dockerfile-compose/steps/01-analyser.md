---
title: Analyser le Dockerfile et le Compose d'origine
points: 30
checks:
  - name: "Hadolint a relevé ADD au lieu de COPY (DL3020)"
    run: |-
      grep -c "DL3020" rapports/hadolint-avant.txt
    expect:
      gt: 0
  - name: "Trivy a relevé l'utilisateur root (DS-0002)"
    run: |-
      python3 -c "import json; r=json.load(open('rapports/config-avant.json')); print(' '.join(sorted({m['ID'] for res in r.get('Results', []) for m in res.get('Misconfigurations') or []})))"
    expect:
      contains: "DS-0002"
  - name: "Les règles Compose trouvent le mode privilégié et le mot de passe en clair"
    run: |-
      python3 -c "import json; print(' '.join(sorted(r['check_id'].split('.')[-1] for r in json.load(open('rapports/compose-avant.json'))['results'])))"
    expect:
      equals: "vigie-compose-privileged vigie-compose-secret-en-clair"
hints:
  - "Trivy config ne lit pas les fichiers Compose : c'est pourquoi on écrit des règles Semgrep pour lui."
---

```bash
cd ~/vigie
source ./outils.sh
hadolint Dockerfile | tee rapports/hadolint-avant.txt
trivy config --format json --output rapports/config-avant.json .
trivy config .
```

Pour le Compose, écris deux règles Semgrep sur du YAML, dans `semgrep/compose.yml` :

```yaml
rules:
  - id: vigie-compose-privileged
    languages: [yaml]
    severity: ERROR
    message: "privileged: true donne au conteneur presque tous les droits de l'hôte. Retire-le et ajoute seulement les capacités nécessaires."
    pattern: "privileged: true"
  - id: vigie-compose-secret-en-clair
    languages: [yaml]
    severity: ERROR
    message: "Secret en clair dans environment : utilise un secret Compose (fichier monté dans /run/secrets)."
    patterns:
      - pattern-inside: |
          environment:
            ...
      - pattern-regex: (?i)\b\w*(PASSWORD|SECRET|TOKEN)\w*\s*:\s*["']?[^"'\s$/]+
```

```bash
nano semgrep/compose.yml
semgrep scan --config semgrep/compose.yml --metrics=off docker-compose.yml
semgrep scan --config semgrep/compose.yml --metrics=off --json --output rapports/compose-avant.json docker-compose.yml
```
