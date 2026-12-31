#!/usr/bin/env bash
# Projet final : le build de nuit, puis tout détruire et tout reconstruire depuis le code, et la procédure
source "$(dirname "$0")/lib.sh"
# L'historique du contre-test (jeton en clair) est effacé par la reconstruction ; le dépôt revient au bon Jenkinsfile
cp "$S/Jenkinsfile-final" memo/Jenkinsfile
pousser "Le Jenkinsfile final"
cp "$S/casc-final.yaml" casc.yaml
touch -d '-2 minutes' casc.yaml
docker compose restart jenkins
attendre_jenkins memo-nuit

docker compose down
docker volume rm "$(basename "$PWD")_jenkins_home"
docker compose up -d --build
attendre_jenkins memo
attendre_agent
[ "$(./outils/lancer.sh memo)" = SUCCESS ]

cat > RECONSTRUIRE.md <<'FIN'
# Reconstruire le Jenkins de l'équipe

## Les secrets (hors de Git)
- `.env` : JENKINS_ADMIN_PASSWORD, MEMO_JETON, AGENT_PUBKEY
- `agent_key` : la clé privée de l'agent (sa partie publique est AGENT_PUBKEY)

## Les commandes
```bash
docker compose down
docker volume rm memo-jenkins_jenkins_home
docker compose up -d --build
./outils/lancer.sh memo
```

## Vérifier
Les jobs memo et memo-nuit, l'agent agent-python connecté, les identifiants agent-ssh et memo-jeton, un build vert.

## Ce qui ne revient pas
L'historique des builds : ce n'est pas de la configuration, et le code, lui, est intact.
FIN
