---
title: L'image et ses plugins figés
points: 40
checks:
  - name: "Jenkins répond, en version 2.580.3"
    run: |-
      curl -sI http://127.0.0.1:8099/login | tr -d '\r' | grep -i '^x-jenkins:' | awk '{print $2}'
    expect:
      equals: "2.580.3"
  - name: "Les plugins sont figés : chaque ligne de plugins.txt a sa version"
    run: |-
      echo "$(grep -cE '^[a-z0-9-]+:[^ ]+$' jenkins/plugins.txt) $(grep -cvE '^\s*(#|$)' jenkins/plugins.txt)" | awk '{print ($1 == $2 && $1 >= 8) ? "figés" : $1 " figés sur " $2}'
    expect:
      equals: "figés"
  - name: "Configuration as Code est installé et actif"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/pluginManager/api/json?depth=1&tree=plugins%5BshortName,active%5D" | python3 -c "import json, sys; print([p['active'] for p in json.load(sys.stdin)['plugins'] if p['shortName'] == 'configuration-as-code'])"
    expect:
      equals: "[True]"
hints:
  - "Jenkins met une à deux minutes à démarrer : docker compose logs -f jenkins, jusqu'à « Jenkins is fully up and running »."
  - "Le mot de passe d'admin vient de .env : set -a; . ./.env; set +a pour le charger dans ton terminal."
---

Crée la structure du Jenkins de l'équipe dans `~/memo-jenkins` :

```bash
mkdir -p ~/memo-jenkins/jenkins && cd ~/memo-jenkins
echo "JENKINS_ADMIN_PASSWORD=$(openssl rand -hex 16)" > .env
printf '.env\nagent_key*\n' > .gitignore
```

`jenkins/plugins.txt`, les plugins **et leurs versions** :

```text
configuration-as-code:2166.v72b_0b_61a_8482
workflow-aggregator:608.v67378e9d3db_1
git:5.11.1
job-dsl:3775.vcb_e6f48888f3
ssh-slaves:3.1097.v868116049892
credentials-binding:728.v902a_273b_8947
junit:1458.1460.vd53b_087eeb_2c
timestamper:1042.v7996c05c9c96
```

`jenkins/Dockerfile` : celui de la théorie. Et `compose.yaml` :

```yaml
services:
  jenkins:
    build: ./jenkins
    environment:
      JENKINS_ADMIN_PASSWORD: ${JENKINS_ADMIN_PASSWORD:?définis JENKINS_ADMIN_PASSWORD dans .env}
    volumes:
      - jenkins_home:/var/jenkins_home
      - ./casc.yaml:/var/jenkins_home/casc.yaml:ro
    ports:
      - "127.0.0.1:8099:8080"
    restart: unless-stopped

volumes:
  jenkins_home:
```

Écris aussi le `casc.yaml` minimal de la théorie, puis démarre :

```bash
cd ~/memo-jenkins
docker compose up -d --build
docker compose logs -f jenkins        # Ctrl+C à « Jenkins is fully up and running »
```
