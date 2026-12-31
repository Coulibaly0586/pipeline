---
title: Le build de nuit
points: 30
checks:
  - name: "Le job memo-nuit existe, et lit le Jenkinsfile du dépôt"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo-nuit/config.xml | grep -cE 'git://git/memo.git|<scriptPath>Jenkinsfile</scriptPath>'
    expect:
      equals: "2"
  - name: "Il se déclenche chaque nuit (cron H 2 * * *)"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo-nuit/config.xml | grep -c '<spec>H 2 \* \* \*</spec>'
    expect:
      equals: "1"
  - name: "Il est défini dans casc.yaml"
    run: |-
      grep -c "pipelineJob('memo-nuit')" casc.yaml
    expect:
      equals: "1"
hints:
  - "Deux pipelineJob dans le même script de jobs:, ou deux scripts : les deux marchent."
---

Ajoute dans `casc.yaml` le job `memo-nuit` de la théorie (même dépôt, même `Jenkinsfile`, avec le déclencheur de nuit), puis redémarre Jenkins.

```bash
cd ~/memo-jenkins
docker compose restart jenkins
./outils/lancer.sh memo-nuit
```
