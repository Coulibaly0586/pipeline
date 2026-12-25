---
title: Extraire Mémo dans un module, sans rien recréer
points: 80
checks:
  - name: "Mémo est géré par le module"
    run: |-
      [ ! -f backend.env ] || source ./backend.env
      terraform state list | grep -Fcx 'module.memo.docker_container.this'
    expect:
      equals: "1"
  - name: "Son volume aussi"
    run: |-
      [ ! -f backend.env ] || source ./backend.env
      terraform state list | grep -Fcx 'module.memo.docker_volume.donnees[0]'
    expect:
      equals: "1"
  - name: "La refactorisation n'a rien changé : plan sans aucun écart"
    run: |-
      source ./backend.env && terraform plan -detailed-exitcode -input=false > /dev/null 2>&1; echo $?
    expect:
      equals: "0"
  - name: "Mémo répond toujours"
    run: |-
      curl -s http://127.0.0.1:8090/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "Après avoir ajouté un module : terraform init (Terraform doit l'installer)."
  - "Si le plan annonce une destruction, un bloc moved manque ou se trompe d'adresse."
---

Le module : `modules/service/main.tf`

```hcl
terraform {
  required_providers {
    docker = {
      source = "kreuzwerker/docker"
    }
  }
}

resource "docker_volume" "donnees" {
  count = var.volume == null ? 0 : 1
  name  = var.volume
}

resource "docker_container" "this" {
  name  = var.nom
  image = var.image_id
  env   = var.env

  networks_advanced {
    name = var.reseau
  }

  dynamic "volumes" {
    for_each = docker_volume.donnees
    content {
      volume_name    = volumes.value.name
      container_path = "/data"
    }
  }
}
```

`modules/service/variables.tf`

```hcl
variable "nom" {
  description = "Nom du conteneur"
  type        = string
}

variable "image_id" {
  description = "Identifiant de l'image à lancer"
  type        = string
}

variable "reseau" {
  description = "Réseau Docker à rejoindre"
  type        = string
}

variable "env" {
  description = "Variables d'environnement (CLE=valeur)"
  type        = list(string)
  default     = []
}

variable "volume" {
  description = "Nom d'un volume à monter sur /data (aucun si null)"
  type        = string
  default     = null
}
```

`modules/service/outputs.tf`

```hcl
output "nom" {
  description = "Nom du conteneur créé"
  value       = docker_container.this.name
}
```

Le `main.tf` racine appelle le module, avec deux blocs `moved` :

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

module "memo" {
  source   = "./modules/service"
  nom      = "memo"
  image_id = docker_image.memo.image_id
  reseau   = docker_network.memo.name
  env      = ["MEMO_ENV=${var.environnement}"]
  volume   = "memo-donnees"
}

# Refactoriser sans rien recréer : on dit à Terraform où les ressources ont « déménagé »
moved {
  from = docker_container.memo
  to   = module.memo.docker_container.this
}

moved {
  from = docker_volume.donnees
  to   = module.memo.docker_volume.donnees[0]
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
  depends_on = [module.memo]
}
```

Et dans `outputs.tf`, l'output `conteneur_memo` lit désormais le module :

```hcl
output "url" {
  description = "Adresse de Mémo, derrière nginx"
  value       = "http://localhost:${var.port_public}"
}

output "conteneur_memo" {
  description = "Nom du conteneur de Mémo"
  value       = module.memo.nom
}
```

```bash
cd ~/memo-infra
mkdir -p modules/service
nano modules/service/main.tf modules/service/variables.tf modules/service/outputs.tf
nano main.tf outputs.tf
source ./backend.env
terraform init
terraform fmt -recursive && terraform validate
terraform plan        # « has moved to » ×2, Plan: 0 to add, 0 to change, 0 to destroy
terraform apply -auto-approve
terraform state list
```
