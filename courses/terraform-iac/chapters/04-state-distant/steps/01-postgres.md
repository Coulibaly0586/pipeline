---
title: Préparer la base du state
points: 30
checks:
  - name: "La base tfstate tourne"
    run: |-
      docker inspect -f '{{.State.Running}}' tfstate
    expect:
      equals: "true"
  - name: "Elle n'écoute que sur la boucle locale"
    run: |-
      docker port tfstate 5432
    expect:
      equals: "127.0.0.1:5433"
  - name: "La chaîne de connexion est dans backend.env, ignoré par Git"
    run: |-
      grep -c '^export PG_CONN_STR=postgres://' backend.env && git check-ignore -q backend.env
    expect:
      exit_code: 0
      equals: "1"
hints:
  - "La base du state n'est PAS gérée par ce même Terraform : elle doit exister avant lui (la poule et l'œuf)."
---

La base qui gardera le state n'est pas gérée par ce Terraform (elle doit exister **avant** lui) :

```bash
cd ~/memo-infra
mdp=$(openssl rand -hex 16)
docker run -d --name tfstate --restart unless-stopped \
  -e POSTGRES_USER=terraform -e POSTGRES_PASSWORD="$mdp" -e POSTGRES_DB=tfstate \
  -v tfstate-donnees:/var/lib/postgresql/data \
  -p 127.0.0.1:5433:5432 postgres:16-alpine
(umask 077; echo "export PG_CONN_STR=postgres://terraform:$mdp@127.0.0.1:5433/tfstate?sslmode=disable" > backend.env)
git init -q 2>/dev/null; printf '.terraform/\n*.tfstate\n*.tfstate.*\nbackend.env\n' >> .gitignore
cat .gitignore
```
