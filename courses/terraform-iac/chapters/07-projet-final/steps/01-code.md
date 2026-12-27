---
title: Le code
points: 30
checks:
  - name: "recette/ est au format de Terraform et passe TFLint"
    run: |-
      terraform fmt -check -recursive recette && docker run --rm -v "$PWD:/data" -w /data ghcr.io/terraform-linters/tflint:v0.66.0 --chdir=recette 2>&1 && echo propre
    expect:
      equals: "propre"
  - name: "Il réutilise le module du cours, avec for_each"
    run: |-
      cd recette && grep -hE '^\s*(source|for_each)\s*=' *.tf | tr -d ' ' | sort -u | paste -sd' '
    expect:
      matches: "for_each=.*source=\"\\.\\./modules/service\""
  - name: "La liste des équipes est une variable typée, documentée, qui refuse une liste vide"
    run: |-
      cd recette && source ../backend.env && terraform plan -var 'equipes=[]' -input=false -no-color 2>&1 | grep -c "Invalid value for variable"
    expect:
      gt: 0
hints:
  - "variable \"equipes\" { type = set(string) … validation { condition = length(var.equipes) > 0 … } }"
  - "module \"memo\" { for_each = var.equipes … nom = \"memo-recette-${each.key}\" … }"
  - "TFLint veut required_version et la version du provider dans le bloc terraform (chapitre 6)."
  - "Lance TFLint depuis ~/memo-infra avec --chdir=recette : en conteneur, ../modules doit rester visible."
---

**Ce qui est attendu**, dans `~/memo-infra/recette/` :

- une variable **`equipes`** (un ensemble de noms), documentée, typée, qui **refuse** une liste vide ;
- le module **`../modules/service`** appelé **une fois par équipe**, avec `for_each` ;
- un code au format de Terraform, qui passe **TFLint**.
