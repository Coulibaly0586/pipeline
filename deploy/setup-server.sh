#!/usr/bin/env bash
# ---------------------------------------------------------------
# Préparation d'un serveur Ubuntu 24.04 neuf pour Pipeline.
# À lancer UNE fois, en root :  bash setup-server.sh "<clé SSH publique de déploiement>"
#
#  1. mises à jour de sécurité automatiques
#  2. Docker Engine (dépôt officiel)
#  3. utilisateur « deploy » (utilisé par la CI pour déployer)
#  4. pare-feu : seuls SSH, HTTP et HTTPS sont ouverts
#  5. SSH : connexion par clé uniquement
# ---------------------------------------------------------------
set -euo pipefail

DEPLOY_KEY="${1:?usage : bash setup-server.sh \"ssh-ed25519 AAAA... ci-deploy\"}"

echo "==> Mises à jour"
apt-get update
apt-get -y upgrade
apt-get -y install ca-certificates curl ufw unattended-upgrades
dpkg-reconfigure -f noninteractive unattended-upgrades

echo "==> Docker Engine (dépôt officiel)"
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${VERSION_CODENAME} stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update
apt-get -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker

echo "==> Utilisateur deploy"
id deploy >/dev/null 2>&1 || useradd --create-home --shell /bin/bash deploy
# ⚠️ Le groupe docker donne des droits équivalents à root : la clé de
# déploiement doit être protégée (secret GitHub, jamais ailleurs).
usermod -aG docker deploy
install -d -m 700 -o deploy -g deploy /home/deploy/.ssh
echo "$DEPLOY_KEY" > /home/deploy/.ssh/authorized_keys
chown deploy:deploy /home/deploy/.ssh/authorized_keys
chmod 600 /home/deploy/.ssh/authorized_keys
install -d -m 750 -o deploy -g deploy /opt/pipeline

echo "==> Pare-feu"
ufw default deny incoming
ufw default allow outgoing
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

echo "==> SSH : clés uniquement"
cat > /etc/ssh/sshd_config.d/10-pipeline.conf <<'EOF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
EOF
systemctl reload ssh

echo "✔ Serveur prêt. Étape suivante : créer /opt/pipeline/.env (voir docs/deploiement.md)"
