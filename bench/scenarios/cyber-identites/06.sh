#!/usr/bin/env bash
# Chapitre 6 : certificats SSH de courte durée, sudo exploité puis réparé
source "$(dirname "$0")/lib.sh"
E=06-privileges/steps
run_block $E/01-certificats.md bash 0
solution emettre.sh $E/01-certificats.md bash 1
sleep 2
run_block $E/01-certificats.md bash 2
run_block $E/02-sudo.md bash 0
docker exec -u exploitation identites-bastion sudo find /etc/shadow -exec id -un ';' | grep -qx root      # le piège fonctionne bien avant la réparation
run_block $E/02-sudo.md bash 1
cp "$S/sudoers" bastion/etc/sudoers
run_block $E/02-sudo.md bash 2
