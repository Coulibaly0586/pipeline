---
title: Confier les mises à jour à Dependabot
points: 10
checks:
  - name: "Dependabot surveille les actions GitHub et le Dockerfile"
    run: |-
      grep -cE 'package-ecosystem: "?(github-actions|docker)"?' .github/dependabot.yml
    expect:
      equals: "2"
hints:
  - "Le fichier va dans .github/ (pas dans .github/workflows/)."
---

Crée `.github/dependabot.yml` :

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
  - package-ecosystem: docker
    directory: /
    schedule:
      interval: weekly
```

```bash
cd ~/memo-ci
nano .github/dependabot.yml
git add .github/dependabot.yml && git commit -m "Dependabot : actions et image de base"
```
