---
title: Bloquer les fuites dès le commit
points: 25
checks:
  - name: "Le hook pre-commit existe, exécutable, et lance Gitleaks"
    run: |-
      test -x .git/hooks/pre-commit && grep -c "gitleaks" .git/hooks/pre-commit
    expect:
      gt: 0
  - name: "Il refuse vraiment un commit contenant un jeton (essai dans un dépôt temporaire)"
    run: |-
      hook="$PWD/.git/hooks/pre-commit"; t=$(mktemp -d); cd "$t" && git init -q
      cp "$hook" .git/hooks/pre-commit
      printf 'TOKEN=%s_%s\n' ghp "Zq7Kd2Lm9Xw4Rt6Yp1Bn8Vc3Hj5Fg0Sa2Ue4" > fuite.env && git add fuite.env
      if git -c user.name=essai -c user.email=essai@example.org commit -qm essai > /dev/null 2>&1; then echo accepte; else echo refuse; fi
      rm -rf "$t"
    expect:
      equals: "refuse"
hints:
  - "git commit --no-verify contourne le hook : c'est pourquoi la CI refait le scan (chapitre 8)."
---

Crée `.git/hooks/pre-commit` :

```bash
#!/usr/bin/env bash
# Refuse le commit si un secret est en train d'être ajouté (Gitleaks, fichiers indexés seulement)
exec docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/src" -w /src \
  zricethezav/gitleaks:v8.30.1 git --pre-commit --staged --redact --no-banner .
```

```bash
cd ~/vigie
nano .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Essaie de commiter un faux jeton :

```bash
printf 'TOKEN=%s_%s\n' ghp "Zq7Kd2Lm9Xw4Rt6Yp1Bn8Vc3Hj5Fg0Sa2Ue4" > config/essai.env
git add config/essai.env
git commit -m "essai"              # refusé : leaks found: 1
git restore --staged config/essai.env && rm config/essai.env
```

Le hook vit dans `.git/`, qui n'est pas versionné : chaque développeur l'installe. Des outils comme `pre-commit` (pre-commit.com) le partagent via un fichier du dépôt.
