---
title: Protéger la production et publier la v1.0.0
points: 40
checks:
  - name: "L'environnement production exige une approbation"
    run: |-
      gh api "repos/$(gh repo view --json nameWithOwner -q .nameWithOwner)/environments/production" -q '[.protection_rules[] | select(.type == "required_reviewers")] | length'
    expect:
      equals: "1"
  - name: "La release v1.0.0 est publiée"
    run: |-
      gh release view v1.0.0 --json tagName,isDraft -q '"\(.tagName) brouillon=\(.isDraft)"'
    expect:
      equals: "v1.0.0 brouillon=false"
hints:
  - "Le job release reste « Waiting » tant que personne n'a approuvé : onglet Actions, bouton Review deployments."
  - "Les approbations d'environnement sont gratuites sur les dépôts publics."
---

**1. Crée l'environnement**, avec toi comme approbateur. Dans le dépôt : *Settings → Environments → New environment* `production`, coche **Required reviewers** et ajoute-toi. Ou avec gh :

```bash
cd ~/memo-ci
repo=$(gh repo view --json nameWithOwner -q .nameWithOwner)
moi=$(gh api user -q .id)
gh api -X PUT "repos/$repo/environments/production" --input - <<EOF
{"reviewers": [{"type": "User", "id": $moi}]}
EOF
```

**2. Crée la version :**

```bash
git tag -a v1.0.0 -m "Mémo 1.0.0 : premier pipeline complet"
git push origin v1.0.0
gh run watch
```

Le job **release** se met en pause : *Waiting for review*. Approuve-le dans l'onglet Actions (*Review deployments → production → Approve*). La release apparaît alors, avec ses notes, et l'image `ghcr.io/<toi>/memo-ci:1.0.0` est publiée.

```bash
gh release view v1.0.0
```
