---
title: Corriger, puis poser la barrière
points: 45
checks:
  - name: "Plus aucune faille HIGH ou CRITICAL dans les dépendances (barrière de CI)"
    run: |-
      source ./outils.sh && trivy fs --quiet --scanners vuln --severity HIGH,CRITICAL --exit-code 1 requirements.txt > /dev/null
  - name: "Les versions restent épinglées exactement"
    run: |-
      grep -vE '^\s*(#|$)' requirements.txt | grep -vc '=='
    expect:
      equals: "0"
  - name: "PyYAML est en version 6"
    run: |-
      grep -i '^pyyaml==' requirements.txt
    expect:
      matches: "(?i)^pyyaml==6\\."
hints:
  - "grep -vc '==' compte les lignes SANS == : il en faut zéro."
---

Monte les deux bibliothèques vers des versions corrigées, toujours épinglées. Remplace le contenu de `requirements.txt` :

```
# Dépendances de Vigie (versions épinglées, surveillées par Trivy)
PyYAML==6.0.4
requests==2.34.2
```

```bash
cd ~/vigie
nano requirements.txt
source ./outils.sh
trivy fs --scanners vuln --severity HIGH,CRITICAL --exit-code 1 requirements.txt
echo "code de sortie : $?"         # 0 : la barrière laisse passer
git commit -am "Monte PyYAML et requests vers des versions corrigées"
```

Remets un instant `PyYAML==5.3.1` et relance : le code de sortie repasse à 1. C'est ce code qui arrêtera la CI au chapitre 8.
