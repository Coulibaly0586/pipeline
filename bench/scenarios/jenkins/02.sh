#!/usr/bin/env bash
# Chapitre 2 : l'agent SSH python, sa clé dans les identifiants, le contrôleur sans exécuteur
source "$(dirname "$0")/lib.sh"
ssh-keygen -q -t ed25519 -N '' -f agent_key -C agent-jenkins
chmod 644 agent_key            # lisible par l'utilisateur jenkins du conteneur (machine jetable)
echo "AGENT_PUBKEY='$(cat agent_key.pub)'" >> .env
mkdir -p agent && cp "$S/agent/Dockerfile" agent/Dockerfile
cp "$S/compose-02.yaml" compose.yaml
cp "$S/casc-02.yaml" casc.yaml
docker compose up -d --build
docker compose restart jenkins
attendre_jenkins
attendre_agent
