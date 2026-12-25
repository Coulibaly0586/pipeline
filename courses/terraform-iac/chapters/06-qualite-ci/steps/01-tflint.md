---
title: Corriger les avertissements de TFLint
points: 40
checks:
  - name: "TFLint ne relève plus rien"
    run: |-
      docker run --rm -v "$PWD:/data" -w /data ghcr.io/terraform-linters/tflint:v0.66.0 --recursive
  - name: "Le module déclare la version de Terraform et celle du provider"
    run: |-
      grep -c -e 'required_version' -e 'version = ">= 4.7.0"' modules/service/main.tf
    expect:
      equals: "2"
hints:
  - "TFLint tourne en conteneur : rien à installer."
---

```bash
cd ~/memo-infra
docker run --rm -v "$PWD:/data" -w /data ghcr.io/terraform-linters/tflint:v0.66.0 --recursive
```

Deux avertissements, dans le module : il ne dit ni quelle version de Terraform il exige, ni quelle version du provider il accepte. Un module réutilisé dans d'autres projets doit l'annoncer. Remplace le bloc `terraform` de `modules/service/main.tf` :

```hcl
terraform {
  required_version = ">= 1.17"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = ">= 4.7.0"
    }
  }
}
```

Un module donne une version **minimale** (`>=`) ; c'est le module racine qui **épingle** exactement (`4.7.0`).
