#!/usr/bin/env bash
# Chapitre 5 : le module, appelé avec deux blocs moved
source "$(dirname "$0")/lib.sh"
source ./backend.env
s=05-modules/steps/01-module.md
mkdir -p modules/service
block $s hcl 0 > modules/service/main.tf
block $s hcl 1 > modules/service/variables.tf
block $s hcl 2 > modules/service/outputs.tf
block $s hcl 3 > main.tf
block $s hcl 4 > outputs.tf
terraform init -input=false
terraform fmt -check -recursive
terraform apply -auto-approve -input=false
