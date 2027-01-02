#!/bin/sh
# Se connecter au bastion avec une clé et son certificat :
#   ./enligne sh outils/ssh.sh CLE UTILISATEUR [COMMANDE…]
# La clé est copiée dans le conteneur, avec les droits stricts que ssh exige.
cle=$1 utilisateur=$2; shift 2
d=$(mktemp -d); cat "$cle" > "$d/cle"; chmod 600 "$d/cle"; cat "$cle-cert.pub" > "$d/cle-cert.pub" 2> /dev/null || true
exec ssh -i "$d/cle" -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=5 -o LogLevel=ERROR \
  -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null "$utilisateur@bastion" "$@"
