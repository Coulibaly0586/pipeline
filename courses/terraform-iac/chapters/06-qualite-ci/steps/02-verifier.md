---
title: Le script de vérification
points: 40
checks:
  - name: "./verifier.sh passe : format, validité, bonnes pratiques et aucun écart"
    run: |-
      ./verifier.sh
    expect:
      exit_code: 0
      contains: "Tout est vert."
  - name: "Il échoue si le code est mal formé (essai sur une copie)"
    run: |-
      d=$(mktemp -d) && cp -r *.tf modules app nginx.conf verifier.sh backend.env .terraform .terraform.lock.hcl "$d"/ 2>/dev/null
      printf 'variable "mal_forme" {\ntype=string\n}\n' >> "$d/variables.tf"
      (cd "$d" && ./verifier.sh > /dev/null 2>&1) && r=accepte || r=refuse; rm -rf "$d"; echo "$r"
    expect:
      equals: "refuse"
hints:
  - "terraform fmt -recursive corrige la mise en forme ; fmt -check se contente de la vérifier."
---

`~/memo-infra/verifier.sh` :

```bash
#!/usr/bin/env bash
# Vérifications du code Terraform : sur le poste comme dans la CI.
set -uo pipefail
cd "$(dirname "$0")"
# shellcheck source=/dev/null
[ -f backend.env ] && source ./backend.env

echecs=0
etape() {
  local nom=$1
  shift
  if "$@" > /dev/null 2>&1; then echo "✔ $nom"; else echo "✘ $nom"; echecs=$((echecs + 1)); fi
}

etape "Format (terraform fmt)" terraform fmt -check -recursive
etape "Validité (terraform validate)" terraform validate
etape "Bonnes pratiques (TFLint)" docker run --rm -v "$PWD:/data" -w /data ghcr.io/terraform-linters/tflint:v0.66.0 --recursive
etape "Aucun écart avec l'infrastructure (plan)" terraform plan -detailed-exitcode -input=false -lock-timeout=30s

echo
if [ "$echecs" -eq 0 ]; then echo "Tout est vert."; else echo "$echecs vérification(s) en échec."; exit 1; fi
```

```bash
cd ~/memo-infra
nano verifier.sh && chmod +x verifier.sh
./verifier.sh
```

✔️ **Fin des chapitres.** L'infrastructure de Mémo est décrite en code : image construite, volume, application et proxy, paramétrés par des variables, avec un state distant verrouillé dans PostgreSQL, un module réutilisable refactorisé sans rien recréer, et un script de vérification prêt pour la CI. Reste le **projet final** : l'environnement de recette. Quand tu auras tout fini : `terraform destroy` dans `recette/` puis à la racine, et enfin `docker rm -f tfstate`.
