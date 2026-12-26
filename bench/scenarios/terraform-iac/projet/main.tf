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
