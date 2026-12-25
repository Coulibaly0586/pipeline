---
title: Refuser une valeur dangereuse
points: 30
checks:
  - name: "Un port inférieur à 1024 est refusé dès le plan, avec le message prévu"
    run: |-
      terraform plan -var port_public=80 -input=false -no-color 2>&1
    expect:
      contains: "entre 1024 et 65535"
  - name: "La variable est documentée et typée"
    run: |-
      grep -A3 'variable "port_public"' variables.tf | grep -c -e 'description' -e 'type        = number'
    expect:
      equals: "2"
hints:
  - "Une validation est vérifiée avant tout appel à Docker : l'erreur est immédiate et claire."
---

```bash
cd ~/memo-infra
terraform plan -var port_public=80             # refusé : « entre 1024 et 65535 »
terraform plan -var port_public=9090           # accepté : le proxy serait remplacé (nouveau port)
TF_VAR_port_public=9090 terraform plan         # même chose, par l'environnement
```

Ne lance pas `apply` avec 9090 : les vérifications attendent le port 8090.
