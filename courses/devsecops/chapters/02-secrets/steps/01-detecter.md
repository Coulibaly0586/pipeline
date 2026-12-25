---
title: Scanner l'historique avec Gitleaks
points: 30
checks:
  - name: "Le rapport signale un jeton GitHub dans config/alertes.env"
    run: |-
      python3 -c "import json; print(' '.join(sorted({f['RuleID'] + ':' + f['File'] for f in json.load(open('rapports/gitleaks.json'))})))"
    expect:
      contains: "github-pat:config/alertes.env"
  - name: "Le secret est masqué dans le rapport (--redact)"
    run: |-
      python3 -c "import json; print({f['Secret'] for f in json.load(open('rapports/gitleaks.json'))})"
    expect:
      contains: "REDACTED"
  - name: "Le commit fautif est identifié"
    run: |-
      python3 -c "import json; print(json.load(open('rapports/gitleaks.json'))[0]['Message'])"
    expect:
      equals: "Première version de Vigie"
hints:
  - "Gitleaks renvoie le code 1 quand il trouve une fuite : c'est ce qui fera échouer la CI."
---

```bash
cd ~/vigie
source ./outils.sh
gitleaks git --redact --report-format json --report-path rapports/gitleaks.json .
echo "code de sortie : $?"         # 1 : fuite trouvée
python3 -m json.tool rapports/gitleaks.json | head -30
```

Le rapport donne la règle, le fichier, la ligne, **le commit**, son auteur et sa date : tout ce qu'il faut pour savoir depuis quand le secret est exposé.

```bash
git show --stat "$(python3 -c "import json; print(json.load(open('rapports/gitleaks.json'))[0]['Commit'])")"
```
