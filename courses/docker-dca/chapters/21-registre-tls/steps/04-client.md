---
title: Faire confiance au registre et pousser en HTTPS
points: 30
checks:
  - name: "La CA est installée pour registry.nourri.local:5000"
    run: |-
      test -f /etc/docker/certs.d/registry.nourri.local:5000/ca.crt
  - name: "Le catalogue est accessible en HTTPS avec tes identifiants"
    run: |-
      CRED=$(python3 -c "import json, os, base64; c = json.load(open(os.path.expanduser('~/.docker/config.json'))); print(base64.b64decode(c['auths']['registry.nourri.local:5000']['auth']).decode())")
      curl -s --cacert ~/registry/certs/ca.crt -u "$CRED" https://registry.nourri.local:5000/v2/_catalog
    expect:
      exit_code: 0
      contains: "nourri-nextjs"
hints:
  - "Le nom du dossier doit être exactement registry.nourri.local:5000, avec le port."
  - "Pas besoin de redémarrer Docker après avoir copié la CA."
---

```bash
sudo mkdir -p /etc/docker/certs.d/registry.nourri.local:5000
sudo cp ~/registry/certs/ca.crt /etc/docker/certs.d/registry.nourri.local:5000/ca.crt

echo 'MotDePasse!2025' | docker login registry.nourri.local:5000 -u nourri --password-stdin   # ✅
docker tag nourri-nextjs:1.0.0 registry.nourri.local:5000/nourri-nextjs:1.0.0
docker push registry.nourri.local:5000/nourri-nextjs:1.0.0
curl --cacert ~/registry/certs/ca.crt -u nourri:'MotDePasse!2025' https://registry.nourri.local:5000/v2/_catalog
```

Re-pousse aussi `nourri-strapi:1.0.0-alpine`, puis re-signe les deux images avec Cosign (chapitre 20), cette fois **sans** `--allow-insecure-registry`.

✔️ **Fin du module Registre** : ton registre est privé, authentifié et chiffré ; tes images sont versionnées et signées.
