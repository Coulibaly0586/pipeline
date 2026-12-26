#!/usr/bin/env bash
# Projet final, partie 3 : Dockerfile durci, image, securite.sh
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cd ~/relais
cp "$P/Dockerfile" "$P/securite.sh" . && chmod +x securite.sh
docker build -q -t relais:1.0.0 .
./securite.sh
git add Dockerfile securite.sh
git -c user.name=Banc -c user.email=banc@example.com commit -qm "Image durcie et barrières de sécurité"
