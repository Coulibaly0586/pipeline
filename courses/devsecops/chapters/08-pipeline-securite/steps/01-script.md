---
title: Assembler le script de sécurité
points: 50
checks:
  - name: "./securite.sh passe, et ses sept barrières sont vertes"
    run: |-
      ./securite.sh > rapports/securite.txt; code=$?
      grep -c '^✔ ' rapports/securite.txt; exit "$code"
    expect:
      exit_code: 0
      equals: "7"
  - name: "Le travail est commité, le dépôt est propre"
    run: |-
      git status --porcelain | wc -l
    expect:
      equals: "0"
hints:
  - "Chaque barrière affiche ✔ ou ✘ : lance la commande d'une barrière en échec à la main pour voir le détail."
  - "L'image vigie:1.0.0 doit exister (docker compose build, chapitre 6)."
---

Crée `~/vigie/securite.sh` :

```bash
#!/usr/bin/env bash
# Pipeline de sécurité de Vigie : chaque barrière doit passer, sinon code de sortie 1.
# Le même script tourne sur le poste du développeur et dans la CI.
set -uo pipefail
cd "$(dirname "$0")"
# shellcheck source=outils.sh
source ./outils.sh

echecs=0
barriere() {
  local nom=$1
  shift
  if "$@" > /dev/null 2>&1; then
    echo "✔ $nom"
  else
    echo "✘ $nom"
    echecs=$((echecs + 1))
  fi
}

barriere "Secrets : tout l'historique Git (Gitleaks)" gitleaks git --redact --no-banner .
barriere "Dépendances : HIGH et CRITICAL (Trivy)" trivy fs --quiet --scanners vuln --severity HIGH,CRITICAL --exit-code 1 requirements.txt
barriere "Code : règles de l'équipe (Semgrep)" semgrep scan --config semgrep/regles.yml --metrics=off --error --quiet app.py
barriere "Dockerfile : bonnes pratiques (Hadolint)" hadolint Dockerfile
barriere "Configuration : HIGH et CRITICAL (Trivy)" trivy config --quiet --severity HIGH,CRITICAL --exit-code 1 .
barriere "Compose : règles de l'équipe (Semgrep)" semgrep scan --config semgrep/compose.yml --metrics=off --error --quiet docker-compose.yml
barriere "Image : CRITICAL corrigeables (Trivy)" trivy image --quiet --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 vigie:1.0.0

echo
if [ "$echecs" -eq 0 ]; then
  echo "Toutes les barrières sont vertes."
else
  echo "$echecs barrière(s) en échec."
  exit 1
fi
```

```bash
cd ~/vigie
nano securite.sh
chmod +x securite.sh
./securite.sh
docker compose down                    # le conteneur du chapitre 6 n'est plus utile
git add securite.sh
git commit -m "Pipeline de sécurité : sept barrières"
git status                             # rien à commiter
```
