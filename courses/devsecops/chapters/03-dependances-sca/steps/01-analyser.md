---
title: Analyser les dépendances de Vigie
points: 35
checks:
  - name: "Le rapport d'origine trouve une faille CRITIQUE dans PyYAML 5.3.1"
    run: |-
      python3 -c "
      import json
      r = json.load(open('rapports/sca-avant.json'))
      v = [x for res in r.get('Results', []) for x in res.get('Vulnerabilities') or []]
      print(sorted({x['PkgName'] + '@' + x['InstalledVersion'] + ':' + x['Severity'] for x in v if x['Severity'] == 'CRITICAL'}))"
    expect:
      contains: "PyYAML@5.3.1:CRITICAL"
  - name: "rapports/sca-avant.txt résume les failles en tableau"
    run: |-
      grep -c "requirements.txt" rapports/sca-avant.txt
    expect:
      gt: 0
hints:
  - "Le premier lancement de Trivy télécharge sa base de vulnérabilités (quelques dizaines de Mo)."
---

```bash
cd ~/vigie
source ./outils.sh
cat requirements.txt
trivy fs --scanners vuln requirements.txt | tee rapports/sca-avant.txt
trivy fs --scanners vuln --format json --output rapports/sca-avant.json requirements.txt
```

Pour chaque faille, Trivy donne la bibliothèque, la version installée, l'identifiant CVE, la gravité et **la version qui la corrige**. Ouvre le lien de la faille critique de PyYAML : elle permet d'exécuter du code arbitraire en chargeant un fichier YAML piégé.
