---
title: L'agent python
points: 50
checks:
  - name: "L'agent agent-python est connecté"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/computer/agent-python/api/json?tree=offline" | python3 -c "import json, sys; print('connecté' if not json.load(sys.stdin)['offline'] else 'déconnecté')"
    expect:
      equals: "connecté"
  - name: "Il porte l'étiquette python"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/computer/agent-python/api/json?tree=assignedLabels%5Bname%5D" | python3 -c "import json, sys; print(' '.join(sorted(l['name'] for l in json.load(sys.stdin)['assignedLabels'])))"
    expect:
      contains: "python"
  - name: "L'agent a Python et pytest"
    run: |-
      docker compose exec -T agent sh -c 'python3 -m pytest --version' 2>&1 | grep -c '^pytest'
    expect:
      equals: "1"
  - name: "La clé privée est un identifiant de Jenkins (agent-ssh), pas une ligne de casc.yaml"
    run: |-
      set -a; . ./.env; set +a; n=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/credentials/store/system/domain/_/api/json?tree=credentials%5Bid%5D" | python3 -c "import json, sys; print(sum(c['id'] == 'agent-ssh' for c in json.load(sys.stdin)['credentials']))"); echo "$n $(grep -c 'PRIVATE KEY' casc.yaml)"
    expect:
      equals: "1 0"
hints:
  - "ssh-keygen -t ed25519 -N '' -f agent_key : agent_key (privée, montée dans Jenkins) et agent_key.pub (publique, donnée à l'agent)."
  - "L'agent ne se connecte pas ? Dans l'interface, la page de l'agent agent-python affiche le journal de connexion SSH."
  - "La clé publique se passe par .env : echo \"AGENT_PUBKEY='$(cat agent_key.pub)'\" >> .env (entre guillemets : la clé contient une espace)"
  - "« Permission denied » sur /run/secrets/agent_key dans les journaux de Jenkins ? Le conteneur lit la clé avec son utilisateur jenkins (UID 1000) : si ton UID est différent, chmod 644 agent_key (sur ton poste de laboratoire seulement)."
---

Ajoute l'agent de l'équipe :

1. une paire de clés dédiée (`agent_key`, `agent_key.pub`), **hors de Git** ;
2. `agent/Dockerfile` : l'image `jenkins/ssh-agent:9.11.0-jdk21`, plus Python 3 et pytest ;
3. dans `compose.yaml`, le service `agent` (sa clé publique vient de `.env`), et la clé privée montée dans Jenkins sur `/run/secrets/agent_key` ;
4. dans `casc.yaml`, l'identifiant `agent-ssh` et le nœud `agent-python` de la théorie.

```dockerfile
# agent/Dockerfile
FROM jenkins/ssh-agent:9.11.0-jdk21
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pytest git \
 && rm -rf /var/lib/apt/lists/*
```

```yaml
# compose.yaml : ce qui change
  jenkins:
    # …
    volumes:
      - jenkins_home:/var/jenkins_home
      - ./casc.yaml:/var/jenkins_home/casc.yaml:ro
      - ./agent_key:/run/secrets/agent_key:ro
  agent:
    build: ./agent
    environment:
      JENKINS_AGENT_SSH_PUBKEY: ${AGENT_PUBKEY:?définis AGENT_PUBKEY dans .env}
    restart: unless-stopped
```

```bash
cd ~/memo-jenkins
ssh-keygen -q -t ed25519 -N '' -f agent_key -C agent-jenkins
echo "AGENT_PUBKEY='$(cat agent_key.pub)'" >> .env     # entre guillemets : la clé contient une espace
docker compose up -d --build
```
