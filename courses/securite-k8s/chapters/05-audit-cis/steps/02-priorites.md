---
title: Prioriser les recommandations
points: 40
checks:
  - name: "priorites.md retient au moins trois recommandations"
    run: |-
      grep -cE "^- [0-9]+(\.[0-9]+)+ " priorites.md
    expect:
      gt: 2
  - name: "Chacune est bien en FAIL ou WARN dans le rapport"
    run: |-
      for id in $(grep -oE "^- [0-9]+(\.[0-9]+)+" priorites.md | cut -c3-); do grep -qE "^\[(FAIL|WARN)\] $id " cis.txt || echo "absente : $id"; done; echo fin
    expect:
      equals: "fin"
  - name: "Chacune est justifiée : corriger, ou pourquoi elle ne s'applique pas ici"
    run: |-
      grep -cE "^- [0-9]+(\.[0-9]+)+ .{20,}" priorites.md
    expect:
      gt: 2
hints:
  - "Format attendu, une ligne par recommandation : - 1.2.16 corriger : … (ou : sans objet en lab, car …)"
  - "Commence par ce qui touche l'API, les secrets et l'accès au kubelet."
---

Choisis au moins **trois** recommandations en `FAIL` ou `WARN`, et pour chacune décide : **corriger** (en production), ou **sans objet** dans ce contexte, en disant pourquoi. Note-les dans `priorites.md`, une ligne par recommandation, qui commence par son numéro :

```markdown
# Audit CIS du cluster secu : priorités

- 1.2.16 corriger en production : activer les journaux d'audit du serveur d'API (--audit-log-path), pour savoir qui a fait quoi.
- 1.2.27 corriger en production : chiffrer les Secrets au repos dans etcd (--encryption-provider-config).
- 4.2.6 sans objet en lab : kind gère lui-même le kubelet ; en production, vérifier --protect-kernel-defaults.
```

Prends les numéros **dans ton rapport** (`grep -E "^\[(FAIL|WARN)\]" cis.txt`) : ils varient selon la version de Kubernetes et du benchmark.

Ce tri, argumenté, est exactement ce qu'on attend d'un ingénieur DevSecOps face à un audit : pas « tout est rouge », mais « voici ce qui compte, et pourquoi ». Reste le **projet final** : préparer seul le namespace d'une nouvelle équipe.
