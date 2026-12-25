---
title: Installer kind, kubectl et Helm
points: 30
checks:
  - name: "kind est installé, en version 0.33.0"
    run: |-
      kind version
    expect:
      contains: "v0.33.0"
  - name: "kubectl est installé, en version 1.37"
    run: |-
      kubectl version --client
    expect:
      contains: "v1.37."
  - name: "Helm est installé, en version 4"
    run: |-
      helm version --short
    expect:
      matches: "^v4\\."
hints:
  - "sha256sum -c vérifie qu'un binaire téléchargé est bien celui publié : jamais d'installation sans cette vérification."
  - "Docker est nécessaire : kind fait tourner les nœuds dans des conteneurs (cours Docker, chapitre 02)."
---

Trois binaires, trois versions épinglées, trois **vérifications de somme de contrôle** :

```bash
mkdir -p ~/memo-k8s && cd ~/memo-k8s
# kind
curl -fsSLo kind https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64
curl -fsSL https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64.sha256sum | awk '{print $1"  kind"}' | sha256sum -c -
sudo install -m 755 kind /usr/local/bin/kind && rm kind
# kubectl
curl -fsSLO "https://dl.k8s.io/release/v1.37.4/bin/linux/amd64/kubectl"
echo "$(curl -fsSL https://dl.k8s.io/release/v1.37.4/bin/linux/amd64/kubectl.sha256)  kubectl" | sha256sum -c -
sudo install -m 755 kubectl /usr/local/bin/kubectl && rm kubectl
# Helm
curl -fsSLO https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz
echo "$(curl -fsSL https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz.sha256sum | awk '{print $1}')  helm-v4.3.3-linux-amd64.tar.gz" | sha256sum -c -
tar -xzf helm-v4.3.3-linux-amd64.tar.gz linux-amd64/helm && sudo install -m 755 linux-amd64/helm /usr/local/bin/helm && rm -rf linux-amd64 helm-*.tar.gz
kind version && kubectl version --client && helm version --short
```

(Sur un processeur ARM, remplace `amd64` par `arm64`.)
