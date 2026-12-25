---
title: Paramétrer avec des variables et des outputs
points: 50
checks:
  - name: "L'output url donne l'adresse de Mémo"
    run: |-
      terraform output -raw url
    expect:
      equals: "http://localhost:8090"
  - name: "Mémo reçoit l'environnement défini dans terraform.tfvars"
    run: |-
      docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' memo | grep '^MEMO_ENV='
    expect:
      equals: "MEMO_ENV=terraform"
  - name: "La configuration est conforme au code"
    run: |-
      terraform plan -detailed-exitcode -input=false > /dev/null 2>&1; echo $?
    expect:
      equals: "0"
hints:
  - "terraform.tfvars est chargé automatiquement : pas besoin de -var-file pour lui."
---

`~/memo-infra/variables.tf` :

```hcl
variable "port_public" {
  description = "Port de la machine qui publie Mémo (par nginx)"
  type        = number
  default     = 8090

  validation {
    condition     = var.port_public >= 1024 && var.port_public <= 65535
    error_message = "Le port public doit être compris entre 1024 et 65535 (en dessous, il faut être root)."
  }
}

variable "environnement" {
  description = "Nom de l'environnement, transmis à Mémo"
  type        = string
  default     = "formation"
}
```

`~/memo-infra/outputs.tf` :

```hcl
output "url" {
  description = "Adresse de Mémo, derrière nginx"
  value       = "http://localhost:${var.port_public}"
}

output "conteneur_memo" {
  description = "Nom du conteneur de Mémo"
  value       = docker_container.memo.name
}
```

`~/memo-infra/terraform.tfvars` :

```hcl
environnement = "terraform"
```

Et dans `main.tf`, remplace les deux valeurs en dur par les variables. Voici le fichier complet :

```hcl
terraform {
  required_version = ">= 1.17"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "4.7.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "memo" {
  name = "memo"
}

resource "docker_image" "memo" {
  name = "memo:terraform"
  build {
    context = "${path.module}/app"
  }
  triggers = {
    code = filesha256("${path.module}/app/memo.py")
  }
}

resource "docker_volume" "donnees" {
  name = "memo-donnees"
}

resource "docker_container" "memo" {
  name  = "memo"
  image = docker_image.memo.image_id
  env   = ["MEMO_ENV=${var.environnement}"]

  networks_advanced {
    name = docker_network.memo.name
  }
  volumes {
    volume_name    = docker_volume.donnees.name
    container_path = "/data"
  }
}

resource "docker_image" "nginx" {
  name = "nginx:1.29-alpine"
}

resource "docker_container" "proxy" {
  name  = "memo-proxy"
  image = docker_image.nginx.image_id

  networks_advanced {
    name = docker_network.memo.name
  }
  ports {
    internal = 80
    external = var.port_public
  }
  upload {
    file    = "/etc/nginx/conf.d/default.conf"
    content = file("${path.module}/nginx.conf")
  }
  depends_on = [docker_container.memo]
}
```

```bash
cd ~/memo-infra
nano variables.tf outputs.tf terraform.tfvars main.tf
terraform fmt && terraform validate
terraform plan             # Mémo est remplacé (-/+) : son environnement change
terraform apply -auto-approve
terraform output
```
