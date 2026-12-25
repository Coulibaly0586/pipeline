---
title: Révoquer, puis documenter la fuite
points: 25
checks:
  - name: "Le scan de l'historique est vert : la fuite connue est documentée"
    run: |-
      source ./outils.sh && gitleaks git --redact --no-banner . > /dev/null 2>&1
  - name: ".gitleaksignore indique que le jeton a été révoqué, et quand"
    run: |-
      grep -Eic '^#.*révoqué.*[0-9]{4}-[0-9]{2}-[0-9]{2}' .gitleaksignore
    expect:
      gt: 0
hints:
  - "L'empreinte (Fingerprint) a la forme commit:fichier:règle:ligne ; une par ligne dans .gitleaksignore."
---

**1. Révoquer.** Ici, le jeton est factice. Pour un vrai jeton GitHub : *Settings → Developer settings → Personal access tokens → Delete*, **avant toute autre action**.

**2. Remplacer**, hors du dépôt : le nouveau jeton irait dans une variable d'environnement du serveur ou un secret de la CI, jamais dans `config/`.

**3. Documenter.** Ajoute l'empreinte de la fuite à `.gitleaksignore`, avec un commentaire daté :

```bash
cd ~/vigie
{
  echo "# Jeton GitHub de config/alertes.env : révoqué le $(date +%F), remplacé par un secret de la CI"
  python3 -c "import json; [print(f['Fingerprint']) for f in json.load(open('rapports/gitleaks.json'))]"
} >> .gitleaksignore
cat .gitleaksignore
source ./outils.sh
gitleaks git --redact . && echo "historique : plus de fuite non traitée"
git add .gitleaksignore && git commit -m "Documente le jeton révoqué"
```

Toute **nouvelle** fuite fera de nouveau échouer le scan : seule celle-ci, révoquée, est acceptée.
