#!/usr/bin/env bash
# Chapitre 3 : variables, outputs, terraform.tfvars
source "$(dirname "$0")/lib.sh"
s=03-variables-outputs/steps/01-variables.md
block $s hcl 0 > variables.tf
block $s hcl 1 > outputs.tf
block $s hcl 2 > terraform.tfvars
block $s hcl 3 > main.tf
terraform fmt -check
terraform apply -auto-approve -input=false
attendre http://127.0.0.1:8090/sante
