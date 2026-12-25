---
title: Créer une première infrastructure
points: 55
checks:
  - name: "Le provider Docker est épinglé en 4.7.0 dans le fichier de verrouillage"
    run: |-
      grep -A1 'registry.terraform.io/kreuzwerker/docker' .terraform.lock.hcl | grep -c '"4.7.0"'
    expect:
      equals: "1"
  - name: "Le conteneur proxy est géré par Terraform"
    run: |-
      [ ! -f backend.env ] || source ./backend.env
      terraform state list | grep -Fcx 'docker_container.proxy'
    expect:
      equals: "1"
  - name: "nginx répond sur le port 8090"
    run: |-
      curl -s http://127.0.0.1:8090
    expect:
      contains: "nginx"
hints:
  - "terraform init télécharge le provider dans .terraform/ : à relancer après tout changement de provider."
  - "Le port 8090 est déjà pris ? ss -ltnp | grep 8090"
---

`~/memo-infra/main.tf` :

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
    external = 8090
  }
}
```

```bash
cd ~/memo-infra
nano main.tf
terraform fmt              # met le code en forme
terraform init             # télécharge le provider
terraform validate
terraform plan             # 3 to add : rien n'est encore créé
terraform apply            # tape yes
curl -s http://127.0.0.1:8090 | grep title
docker ps --filter name=memo-proxy
terraform state list
```
