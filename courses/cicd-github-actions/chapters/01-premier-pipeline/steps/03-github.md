---
title: Publier sur GitHub et voir le pipeline tourner
points: 30
checks:
  - name: "Le dépôt distant est sur GitHub"
    run: |-
      git remote get-url origin
    expect:
      matches: "github\\.com[:/]"
  - name: "Le pipeline a réussi sur GitHub pour ton dernier commit"
    run: |-
      gh run list --workflow ci.yml --commit "$(git rev-parse HEAD)" --limit 1 --json conclusion -q '.[0].conclusion // "aucun pipeline"'
    expect:
      equals: "success"
hints:
  - "Le pipeline met une à deux minutes : gh run watch le suit en direct, puis relance la vérification."
  - "« aucun pipeline » : ton dernier commit n'est pas encore poussé (git push)."
---

La CLI officielle **gh** crée le dépôt et suit les pipelines depuis le terminal :

```bash
# Installation sur Ubuntu / Debian (dépôt officiel de GitHub)
sudo mkdir -p -m 755 /etc/apt/keyrings
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
sudo apt update && sudo apt install -y gh
gh auth login            # GitHub.com, HTTPS, connexion par navigateur
```

Crée le dépôt public et pousse :

```bash
cd ~/memo-ci
gh repo create memo-ci --public --source . --push
gh run watch             # suis le pipeline en direct
gh run list --limit 3
```

Ouvre l'onglet **Actions** du dépôt : chaque étape, sa durée et sa sortie.
