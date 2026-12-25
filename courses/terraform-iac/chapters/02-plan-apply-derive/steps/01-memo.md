---
title: Décrire toute l'infrastructure de Mémo
points: 45
checks:
  - name: "Mémo répond derrière nginx (http://127.0.0.1:8090/sante)"
    run: |-
      curl -s http://127.0.0.1:8090/sante
    expect:
      contains: '"utilisateur": "memo"'
  - name: "L'image de Mémo est construite par Terraform"
    run: |-
      [ ! -f backend.env ] || source ./backend.env
      terraform state list | grep -Fcx 'docker_image.memo'
    expect:
      equals: "1"
  - name: "Les données vivent dans un volume géré par Terraform"
    run: |-
      [ ! -f backend.env ] || source ./backend.env
      terraform state list | grep -Fcx 'docker_volume.donnees'
    expect:
      equals: "1"
hints:
  - "nginx joint Mémo par son nom (memo) : ils partagent le réseau Docker memo."
  - "502 Bad Gateway : Mémo n'est pas encore démarré, ou n'est pas sur le réseau memo."
---

Récupère le code de Mémo (avec son Dockerfile) :

```bash
cd ~/memo-infra
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/cicd-memo
cp -r /tmp/pipeline/projets/cicd-memo app && rm -rf /tmp/pipeline
```

La configuration de nginx, `~/memo-infra/nginx.conf` :

```nginx
server {
    listen 80;
    location / {
        proxy_pass http://memo:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Remplace `main.tf` :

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
  env   = ["MEMO_ENV=formation"]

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
    external = 8090
  }
  upload {
    file    = "/etc/nginx/conf.d/default.conf"
    content = file("${path.module}/nginx.conf")
  }
  depends_on = [docker_container.memo]
}
```

```bash
nano nginx.conf
nano main.tf
terraform fmt && terraform validate
terraform plan             # lis : 4 to add, 1 to change ou to replace (le proxy reçoit sa configuration)
terraform apply
curl -s http://127.0.0.1:8090/sante; echo
```
