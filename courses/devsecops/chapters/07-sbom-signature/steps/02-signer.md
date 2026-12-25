---
title: Signer le SBOM et vérifier la signature
points: 45
checks:
  - name: "La clé privée est chiffrée et ne sera jamais commitée"
    run: |-
      head -1 cosign.key && git check-ignore -q cosign.key
    expect:
      exit_code: 0
      contains: "ENCRYPTED"
  - name: "La signature du SBOM est valide"
    run: |-
      source ./outils.sh && cosign verify-blob --key cosign.pub --bundle rapports/sbom.sigstore.json --insecure-ignore-tlog=true rapports/sbom.cdx.json 2>&1
    expect:
      contains: "Verified OK"
  - name: "Un SBOM modifié est rejeté (essai sur une copie)"
    run: |-
      source ./outils.sh && cp rapports/sbom.cdx.json rapports/.essai.json && echo " " >> rapports/.essai.json
      cosign verify-blob --key cosign.pub --bundle rapports/sbom.sigstore.json --insecure-ignore-tlog=true rapports/.essai.json > /dev/null 2>&1 && r=accepte || r=rejete
      rm -f rapports/.essai.json; echo "$r"
    expect:
      equals: "rejete"
hints:
  - "COSIGN_PASSWORD protège la clé privée ; outils.sh le transmet au conteneur."
  - "Cosign v3 écrit un bundle (--bundle) : signature et métadonnées dans un seul fichier."
---

**1. Une paire de clés.** La clé privée est chiffrée par une phrase de passe :

```bash
cd ~/vigie
source ./outils.sh
export COSIGN_PASSWORD='une phrase de passe solide'
cosign generate-key-pair
echo "cosign.key" >> .gitignore
head -1 cosign.key                   # -----BEGIN ENCRYPTED SIGSTORE PRIVATE KEY-----
```

**2. Signer le SBOM :**

```bash
cosign sign-blob --key cosign.key --use-signing-config=false --tlog-upload=false \
  --bundle rapports/sbom.sigstore.json --yes rapports/sbom.cdx.json
```

**3. Vérifier**, comme le ferait l'équipe qui reçoit l'image (avec la seule clé publique) :

```bash
cosign verify-blob --key cosign.pub --bundle rapports/sbom.sigstore.json \
  --insecure-ignore-tlog=true rapports/sbom.cdx.json          # Verified OK
git add .gitignore cosign.pub && git commit -m "Clé publique de signature"
```

Modifie une copie du SBOM d'un seul espace, puis vérifie-la : la signature est rejetée. Le cours Docker (chapitre 20) applique la même méthode aux **images** elles-mêmes.
