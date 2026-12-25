#!/usr/bin/env bash
# Chapitre 7 : SBOM CycloneDX, paire de clés, signature et vérification du SBOM
source "$(dirname "$0")/lib.sh"
syft vigie:1.0.0 -o cyclonedx-json=rapports/sbom.cdx.json
cosign generate-key-pair
echo "cosign.key" >> .gitignore
cosign sign-blob --key cosign.key --use-signing-config=false --tlog-upload=false \
  --bundle rapports/sbom.sigstore.json --yes rapports/sbom.cdx.json
git add .gitignore cosign.pub && git commit -q -m "Clé publique de signature"
