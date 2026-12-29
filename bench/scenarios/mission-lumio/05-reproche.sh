#!/usr/bin/env bash
# Contre-test : un post-mortem qui cherche un coupable
source "$(dirname "$0")/lib.sh"
cp livrables/post-mortem.md /tmp/post-mortem-lumio.md
echo "- L'équipe de développement aurait dû prévenir l'exploitation (porteur : Inès, échéance : demain)" >> livrables/post-mortem.md
