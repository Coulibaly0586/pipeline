#!/usr/bin/env bash
# Contre-test : un post-mortem qui cherche un coupable
source "$(dirname "$0")/lib.sh"
echo "- Julien aurait dû tester les restaurations avant de partir (porteur : Karim, échéance : demain)" >> livrables/post-mortem.md
