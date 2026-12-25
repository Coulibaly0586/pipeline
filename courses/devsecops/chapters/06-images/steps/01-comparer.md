---
title: Comparer l'image d'origine et l'image durcie
points: 40
checks:
  - name: "L'image d'origine a des failles critiques corrigeables"
    run: |-
      python3 -c "
      import json
      r = json.load(open('rapports/image-avant.json'))
      v = [x for res in r.get('Results', []) for x in res.get('Vulnerabilities') or []]
      print(sum(1 for x in v if x['Severity'] == 'CRITICAL' and x.get('FixedVersion')))"
    expect:
      gt: 0
  - name: "L'image durcie n'en a plus aucune (barrière de CI)"
    run: |-
      source ./outils.sh && trivy image --quiet --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 vigie:1.0.0 > /dev/null
  - name: "Elle est nettement plus petite"
    run: |-
      echo $(( $(docker image inspect -f '{{.Size}}' vigie:avant) / $(docker image inspect -f '{{.Size}}' vigie:1.0.0) ))
    expect:
      gt: 2
hints:
  - "git show <commit>:Dockerfile affiche le Dockerfile tel qu'il était à ce commit ; docker build -f - le lit sur l'entrée standard."
  - "Le scan de l'image d'origine est long : elle contient des milliers de paquets."
---

Reconstruis l'image **d'origine** à partir de l'historique Git, sans toucher à ton Dockerfile :

```bash
cd ~/vigie
premier=$(git rev-list --max-parents=0 HEAD)
git show "$premier:Dockerfile" | docker build -t vigie:avant -f - .
docker compose build                     # l'image durcie : vigie:1.0.0
docker images vigie
```

Scanne les deux :

```bash
source ./outils.sh
trivy image --scanners vuln --format json --output rapports/image-avant.json vigie:avant
trivy image --scanners vuln --severity HIGH,CRITICAL vigie:1.0.0
trivy image --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 vigie:1.0.0 && echo "barrière : verte"
python3 -c "
import json
r = json.load(open('rapports/image-avant.json'))
v = [x for res in r.get('Results', []) for x in res.get('Vulnerabilities') or []]
print(len(v), 'failles dans l image d origine')"
```
