---
title: Produire le SBOM de l'image
points: 35
checks:
  - name: "Le SBOM est au format CycloneDX"
    run: |-
      python3 -c "import json; d=json.load(open('rapports/sbom.cdx.json')); print(d['bomFormat'])"
    expect:
      equals: "CycloneDX"
  - name: "Il inventorie des centaines de composants"
    run: |-
      python3 -c "import json; print(len(json.load(open('rapports/sbom.cdx.json')).get('components', [])))"
    expect:
      gt: 100
  - name: "Il répond à « avons-nous PyYAML, et en quelle version ? »"
    run: |-
      python3 -c "import json; print(sorted({c.get('version') for c in json.load(open('rapports/sbom.cdx.json')).get('components', []) if c.get('name', '').lower() == 'pyyaml'}))"
    expect:
      equals: "['6.0.4']"
hints:
  - "Syft lit l'image dans Docker grâce au socket monté par la fonction syft d'outils.sh."
---

```bash
cd ~/vigie
source ./outils.sh
syft vigie:1.0.0 -o cyclonedx-json=rapports/sbom.cdx.json
syft vigie:1.0.0 -o table | head -20
```

Le SBOM répond en une commande à la question du jour de crise :

```bash
python3 -c "
import json
sbom = json.load(open('rapports/sbom.cdx.json'))
for c in sbom['components']:
    if c['name'].lower() in ('pyyaml', 'openssl', 'libssl3'):
        print(c['name'], c.get('version'))"
```
