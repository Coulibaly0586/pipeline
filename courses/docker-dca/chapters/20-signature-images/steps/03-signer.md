---
title: Signer les images par leur digest, puis vérifier
points: 30
checks:
  - name: "La signature de nourri-nextjs:1.0.0 est valide"
    run: |-
      cosign verify --key ~/cosign/cosign.pub --allow-insecure-registry --insecure-ignore-tlog=true localhost:5000/nourri-nextjs:1.0.0
    expect:
      exit_code: 0
  - name: "La signature de nourri-strapi:1.0.0-alpine est valide"
    run: |-
      cosign verify --key ~/cosign/cosign.pub --allow-insecure-registry --insecure-ignore-tlog=true localhost:5000/nourri-strapi:1.0.0-alpine
    expect:
      exit_code: 0
hints:
  - "Cosign utilise les identifiants de docker login : reconnecte-toi au registre si la vérification répond 401."
  - "Si cosign sign répond que --tlog-upload=false n'est pas supporté, il manque --use-signing-config=false (Cosign v3)."
---

Cosign utilise les identifiants de `docker login` (`~/.docker/config.json`).

```bash
cd ~/cosign
REG=localhost:5000

# 1. Le digest de l'image poussée (on signe le contenu, pas l'étiquette)
DIGEST=$(docker buildx imagetools inspect $REG/nourri-nextjs:1.0.0 --format '{{json .Manifest.Digest}}' | tr -d '"')
echo $DIGEST

# 2. Signer : registre HTTP local, sans publication dans le journal public
cosign sign --key cosign.key --allow-insecure-registry \
  --use-signing-config=false --tlog-upload=false -y $REG/nourri-nextjs@$DIGEST

# 3. Vérifier
cosign verify --key cosign.pub --allow-insecure-registry --insecure-ignore-tlog=true $REG/nourri-nextjs:1.0.0
```

Le message attendu : « The signatures were verified against the specified public key ». Cosign affiche un avertissement sur `--tlog-upload` : c'est normal en v3, l'option reste la plus simple pour un registre privé.

Fais de même pour `nourri-strapi:1.0.0-alpine`. Regarde ensuite où la signature est rangée :

```bash
curl -s -u nourri:'MotDePasse!2025' http://$REG/v2/nourri-nextjs/tags/list
#   … "sha256-9db29348…" : la signature, à côté de l'image
```
