---
title: Installer Cosign
points: 15
checks:
  - name: "cosign est installé"
    run: |-
      cosign version
    expect:
      exit_code: 0
      contains: "GitVersion"
hints:
  - "Sur une VM ARM (Raspberry Pi, Mac Apple Silicon), le binaire est cosign-linux-arm64 : la commande le choisit automatiquement."
---

On épingle une version précise : les options de Cosign ont changé entre la v2 et la v3, et une installation « latest » pourrait casser ce chapitre du jour au lendemain.

```bash
COSIGN_VERSION=v3.1.7
ARCH=$(dpkg --print-architecture 2>/dev/null || uname -m | sed 's/x86_64/amd64/;s/aarch64/arm64/')
curl -LO "https://github.com/sigstore/cosign/releases/download/${COSIGN_VERSION}/cosign-linux-${ARCH}"
sudo install -m 0755 "cosign-linux-${ARCH}" /usr/local/bin/cosign
cosign version
```
