---
title: Le service
points: 40
checks:
  - name: "Chaque équipe a son Mémo derrière nginx : /alpha/sante et /beta/sante"
    run: |-
      echo "$(curl -s http://127.0.0.1:8091/alpha/sante | grep -c '"statut": "ok"') $(curl -s http://127.0.0.1:8091/beta/sante | grep -c '"statut": "ok"')"
    expect:
      equals: "1 1"
  - name: "Chaque équipe a son propre volume"
    run: |-
      docker inspect -f '{{range .Mounts}}{{.Name}}{{end}}' memo-recette-alpha memo-recette-beta | sort -u | wc -l
    expect:
      equals: "2"
  - name: "L'output urls donne l'adresse de chaque équipe"
    run: |-
      cd recette && source ../backend.env && terraform output -json urls | python3 -c "import json, sys; d=json.load(sys.stdin); print(sorted(d), d.get('alpha', '').endswith(':8091/alpha/'))"
    expect:
      equals: "['alpha', 'beta'] True"
  - name: "Aucun écart entre le code de la recette et la réalité"
    run: |-
      cd recette && source ../backend.env && terraform plan -detailed-exitcode -input=false > /dev/null 2>&1; echo $?
    expect:
      equals: "0"
  - name: "Ajouter une équipe ne demande que la variable : gamma serait créée, sans rien d'autre à écrire"
    run: |-
      cd recette && source ../backend.env && terraform plan -var 'equipes=["alpha","beta","gamma"]' -input=false -no-color | grep -cE 'module\.[a-z_]+\["gamma"\]\.docker_container\.this will be created'
    expect:
      equals: "1"
hints:
  - "templatefile(\"nginx.conf.tftpl\", { equipes = var.equipes }) avec une boucle %{ for e in equipes } … %{ endfor } : une location par équipe."
  - "proxy_pass http://memo-recette-alpha:8080/; avec la barre finale : /alpha/sante arrive en /sante chez Mémo."
  - "Un output peut être une map : { for e in var.equipes : e => \"http://localhost:8091/${e}/\" }."
---

**Ce qui est attendu :**

- un nginx sur le port **8091**, dont la configuration est **générée** à partir de la liste des équipes : `/alpha/` mène au Mémo d'alpha, `/beta/` à celui de beta ;
- un **volume par équipe** ;
- un output **`urls`** : une map équipe → adresse (`http://localhost:8091/alpha/`, …) ;
- aucun écart entre le code et la réalité ;
- une troisième équipe qui ne demanderait **que** de changer la variable.

✔️ **Projet terminé.** Un environnement complet, isolé de la production, qui grandit en changeant une ligne : c'est exactement ce qu'on attend de l'infrastructure en code. Prochaine étape : le [cours Ansible](/cours/ansible).
