Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- `schema_name = "recette"` dans le backend : même base, state séparé de la production.
- `for_each = var.equipes` sur le module : une équipe de plus, c'est une valeur de plus dans la variable.
- `templatefile` génère une `location` nginx par équipe ; l'image a son propre nom (`memo:recette`).

## Les fichiers

`recette/main.tf` :

```hcl
# Solution de référence du projet final Terraform (le cours n'en donne pas : le banc en a une)
terraform {
  required_version = ">= 1.17"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "4.7.0"
    }
  }
  # La connexion vient de PG_CONN_STR (backend.env) ; la recette a son propre schéma
  backend "pg" {
    schema_name = "recette"
  }
}

provider "docker" {}

resource "docker_network" "recette" {
  name = "memo-recette"
}

resource "docker_image" "memo" {
  name = "memo:recette"
  build {
    context = "${path.module}/../app"
  }
  triggers = {
    code = filesha256("${path.module}/../app/memo.py")
  }
}

module "memo" {
  source   = "../modules/service"
  for_each = var.equipes

  nom      = "memo-recette-${each.key}"
  image_id = docker_image.memo.image_id
  reseau   = docker_network.recette.name
  env      = ["MEMO_ENV=recette-${each.key}"]
  volume   = "memo-recette-${each.key}-donnees"
}

resource "docker_image" "nginx" {
  name = "nginx:1.29-alpine"
}

resource "docker_container" "proxy" {
  name  = "memo-recette-proxy"
  image = docker_image.nginx.image_id

  networks_advanced {
    name = docker_network.recette.name
  }
  ports {
    internal = 80
    external = var.port_public
  }
  upload {
    file    = "/etc/nginx/conf.d/default.conf"
    content = templatefile("${path.module}/nginx.conf.tftpl", { equipes = var.equipes })
  }
  depends_on = [module.memo]
}
```

`recette/variables.tf` :

```hcl
variable "equipes" {
  description = "Les équipes qui ont chacune leur Mémo de recette"
  type        = set(string)
  default     = ["alpha", "beta"]

  validation {
    condition     = length(var.equipes) > 0
    error_message = "Il faut au moins une équipe."
  }
}

variable "port_public" {
  description = "Port de nginx sur la machine"
  type        = number
  default     = 8091

  validation {
    condition     = var.port_public >= 1024 && var.port_public <= 65535
    error_message = "Le port doit être entre 1024 et 65535."
  }
}
```

`recette/outputs.tf` :

```hcl
output "urls" {
  description = "Adresse du Mémo de chaque équipe, derrière nginx"
  value       = { for e in var.equipes : e => "http://localhost:${var.port_public}/${e}/" }
}
```

`recette/nginx.conf.tftpl` :

```nginx
server {
    listen 80;
%{ for e in equipes ~}
    location /${e}/ {
        proxy_pass http://memo-recette-${e}:8080/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
%{ endfor ~}
}
```
