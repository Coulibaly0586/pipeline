---
title: Installer Terraform
points: 25
checks:
  - name: "Terraform 1.17.3 est installé"
    run: |-
      terraform version
    expect:
      contains: "Terraform v1.17.3"
hints:
  - "sha256sum -c --ignore-missing ne vérifie que les fichiers présents dans le dossier."
  - "Sur un processeur ARM : remplace amd64 par arm64."
---

```bash
sudo apt install -y unzip
mkdir -p ~/memo-infra && cd ~/memo-infra
curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_linux_amd64.zip
curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_SHA256SUMS
sha256sum -c --ignore-missing terraform_1.17.3_SHA256SUMS      # terraform_1.17.3_linux_amd64.zip: OK
unzip -o terraform_1.17.3_linux_amd64.zip terraform
sudo install -m 755 terraform /usr/local/bin/terraform
rm terraform terraform_1.17.3_*
terraform version
terraform -install-autocomplete    # complétion des commandes (relance ton terminal)
```

Pour aller plus loin : HashiCorp signe aussi le fichier `SHA256SUMS` avec GPG, ce qui prouve qu'il n'a pas été remplacé.
