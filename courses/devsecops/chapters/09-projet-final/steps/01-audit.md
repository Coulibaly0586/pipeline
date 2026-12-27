---
title: L'audit
points: 30
checks:
  - name: "rapports/gitleaks.json signale la clé AWS de config/stockage.env, masquée"
    run: |-
      cd ~/relais && python3 -c "import json; r=json.load(open('rapports/gitleaks.json')); print(sorted({f['RuleID'] + ':' + f['File'] for f in r}), {f['Secret'] for f in r})"
    expect:
      equals: "['aws-access-token:config/stockage.env'] {'REDACTED'}"
  - name: "rapports/sca-avant.json trouve des failles HIGH ou CRITICAL dans les dépendances d'origine"
    run: |-
      cd ~/relais && python3 -c "import json; r=json.load(open('rapports/sca-avant.json')); print(len([v for res in r.get('Results', []) for v in res.get('Vulnerabilities') or [] if v['Severity'] in ('HIGH', 'CRITICAL')]))"
    expect:
      gt: 0
  - name: "Tes règles Semgrep trouvent au moins trois failles dans le relais.py d'origine"
    run: |-
      cd ~/relais && source ./outils.sh && git show "$(git rev-list --max-parents=0 HEAD):relais.py" > rapports/origine-relais.py && semgrep scan --config semgrep/regles.yml --metrics=off --json --quiet rapports/origine-relais.py | python3 -c "import json, sys; r=json.load(sys.stdin)['results']; print(len({x['start']['line'] for x in r}))"
    expect:
      gt: 2
hints:
  - "Gitleaks lit tout l'historique : gitleaks git --redact --report-path … (chapitre 2)."
  - "Trivy analyse requirements.txt : trivy fs --scanners vuln --format json (chapitre 3)."
  - "Trois failles de code, trois catégories : désérialisation, hachage de mots de passe, aléa pour un secret."
---

**Ce qui est attendu**, dans `~/relais` :

- `rapports/gitleaks.json` : le scan de **tout l'historique**, secret masqué ;
- `rapports/sca-avant.json` : l'analyse des dépendances **d'origine**, avant toute correction ;
- `semgrep/regles.yml` : **tes** règles, qui trouvent au moins trois failles différentes dans le `relais.py` du premier commit.
