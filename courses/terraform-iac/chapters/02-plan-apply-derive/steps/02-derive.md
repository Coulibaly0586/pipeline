---
title: Détecter et corriger une dérive
points: 35
checks:
  - name: "La dérive a été détectée : rapports/derive.txt annonce la recréation de Mémo"
    run: |-
      grep -cE "docker_container.memo will be created|docker_container.memo must be replaced" rapports/derive.txt
    expect:
      gt: 0
  - name: "Elle est corrigée : plus aucun écart entre le code et la réalité"
    run: |-
      terraform plan -detailed-exitcode -input=false > /dev/null 2>&1; echo $?
    expect:
      equals: "0"
hints:
  - "Code 2 = changements nécessaires, 0 = conforme : c'est ce que lirait une tâche de détection de dérive."
---

Simule un collègue qui « répare » à la main :

```bash
cd ~/memo-infra
mkdir -p rapports
docker rm -f memo                                   # suppression hors de Terraform
terraform plan -detailed-exitcode -no-color | tee rapports/derive.txt
echo "code : ${PIPESTATUS[0]}"                      # 2 : dérive détectée
terraform apply -auto-approve                       # retour à l'état décrit par le code
terraform plan -detailed-exitcode > /dev/null; echo "code : $?"   # 0
curl -s http://127.0.0.1:8090/sante; echo
```

La note écrite avant la suppression est toujours là si tu en avais ajouté une : le **volume**, lui, n'a pas été touché.
