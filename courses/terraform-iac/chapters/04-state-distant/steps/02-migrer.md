---
title: Migrer le state vers PostgreSQL
points: 50
checks:
  - name: "Terraform utilise le backend pg"
    run: |-
      python3 -c "import json; print(json.load(open('.terraform/terraform.tfstate'))['backend']['type'])"
    expect:
      equals: "pg"
  - name: "Le state est rangé dans PostgreSQL"
    run: |-
      docker exec tfstate psql -U terraform -d tfstate -tAc "select name from terraform_remote_state.states"
    expect:
      equals: "default"
  - name: "Terraform lit bien ce state distant"
    run: |-
      source ./backend.env && terraform state list | wc -l
    expect:
      gt: 5
  - name: "Le backend ne contient aucun identifiant dans le code"
    run: |-
      grep -rc "postgres://" --include=*.tf . | grep -v ':0' | wc -l
    expect:
      equals: "0"
hints:
  - "Chaque nouveau terminal : source ./backend.env avant toute commande Terraform."
  - "-migrate-state copie le state local vers le nouveau backend."
---

`~/memo-infra/backend.tf` : le bloc est volontairement vide, la connexion vient de `PG_CONN_STR`.

```hcl
terraform {
  backend "pg" {}
}
```

```bash
cd ~/memo-infra
nano backend.tf
source ./backend.env
terraform init -migrate-state          # réponds yes : le state local est copié dans PostgreSQL
terraform state list
docker exec tfstate psql -U terraform -d tfstate -c "select name from terraform_remote_state.states"
rm -f terraform.tfstate terraform.tfstate.backup     # l'ancien state local n'est plus utile
terraform plan                          # No changes : rien n'a bougé
```

Le verrouillage, en pratique : lance `terraform apply` dans deux terminaux en même temps. Le second attend, ou échoue avec *Error acquiring the state lock* : impossible de corrompre l'infrastructure par deux opérations simultanées.
