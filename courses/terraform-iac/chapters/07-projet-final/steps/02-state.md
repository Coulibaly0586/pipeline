---
title: Le state
points: 30
checks:
  - name: "Le state de la recette est dans PostgreSQL, schéma recette"
    run: |-
      docker exec tfstate psql -U terraform -d tfstate -tAc "select name from recette.states"
    expect:
      contains: "default"
  - name: "Terraform y lit une instance de Mémo par équipe"
    run: |-
      cd recette && source ../backend.env && terraform state list | grep -cE '^module\.[a-z_]+\["(alpha|beta)"\]\.docker_container\.this$'
    expect:
      equals: "2"
  - name: "Aucun identifiant dans le code de la recette"
    run: |-
      grep -rlE "postgres://|password" --include=*.tf recette | wc -l
    expect:
      equals: "0"
  - name: "La production n'a pas bougé : son plan est sans aucun écart"
    run: |-
      source ./backend.env && terraform plan -detailed-exitcode -input=false > /dev/null 2>&1; echo $?
    expect:
      equals: "0"
hints:
  - "backend \"pg\" { schema_name = \"recette\" } : la connexion vient toujours de PG_CONN_STR (backend.env)."
  - "Une image nommée comme celle de la production serait disputée par deux states : donne-lui son propre nom (par exemple memo:recette)."
---

**Ce qui est attendu :**

- un state distant dans la base `tfstate`, mais dans son **propre schéma**, `recette` ;
- une instance de Mémo par équipe, gérée par ce state ;
- aucun identifiant de connexion dans les fichiers `.tf` ;
- la production **intacte** : son plan ne montre aucun écart.
