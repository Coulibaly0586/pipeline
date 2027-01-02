#!/bin/sh
# Installe les réglages du dossier bastion/etc avec les bons droits, puis lance sshd
set -eu
mkdir -p /etc/ssh/akwaba/principals
touch /etc/ssh/akwaba/autorite.pub
[ ! -f /akwaba/autorite.pub ] || cat /akwaba/autorite.pub > /etc/ssh/akwaba/autorite.pub
cat /akwaba/principals/exploitation > /etc/ssh/akwaba/principals/exploitation
cat /akwaba/principals/consultation > /etc/ssh/akwaba/principals/consultation
rm -f /etc/sudoers.d/akwaba
if visudo -cf /akwaba/sudoers > /dev/null 2>&1; then
  cat /akwaba/sudoers > /etc/sudoers.d/akwaba && chmod 440 /etc/sudoers.d/akwaba
else
  echo "sudoers refusé par visudo : aucun droit sudo installé"
fi
chmod -R go-w /etc/ssh/akwaba
echo "bastion prêt"
exec /usr/sbin/sshd -D -e
