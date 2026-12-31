---
title: Le job en code, et le premier build vert
points: 50
checks:
  - name: "Le job memo est un pipeline lu depuis le dépôt (Jenkinsfile)"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo/config.xml | grep -cE 'git://git/memo.git|<scriptPath>Jenkinsfile</scriptPath>'
    expect:
      equals: "2"
  - name: "Le job est défini dans casc.yaml (Job DSL)"
    run: |-
      grep -c "pipelineJob('memo')" casc.yaml
    expect:
      equals: "1"
  - name: "Le dernier build est vert"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/lastBuild/api/json?tree=result" | python3 -c "import json, sys; print(json.load(sys.stdin)['result'])"
    expect:
      equals: "SUCCESS"
  - name: "Il a tourné sur l'agent python, et Jenkins a lu le rapport de tests"
    run: |-
      set -a; . ./.env; set +a; a=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo/lastBuild/consoleText | grep -c 'Running on agent-python'); t=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/lastBuild/testReport/api/json?tree=passCount" | python3 -c "import json, sys; print(json.load(sys.stdin)['passCount'])"); echo "$a $t"
    expect:
      matches: '^[1-9][0-9]* [1-9][0-9]*$'
  - name: "outils/lancer.sh lance un build et donne son résultat"
    run: |-
      ./outils/lancer.sh memo 2> /dev/null | tail -n 1
    expect:
      equals: "SUCCESS"
hints:
  - "Job DSL dans JCasC : la clé jobs:, au même niveau que jenkins: et credentials:."
  - "Un changement de casc.yaml s'applique au redémarrage : docker compose restart jenkins, puis attends « fully up and running »."
  - "Build rouge ? La console du build (interface, ou /job/memo/lastBuild/consoleText) dit quelle étape a échoué."
---

Déclare le job `memo` dans `casc.yaml` (le Job DSL de la théorie), redémarre Jenkins, puis lance le premier build avec ce script, `outils/lancer.sh` :

```bash
#!/usr/bin/env bash
# lancer.sh <job> : lance un build par l'API, attend sa fin, affiche son résultat
set -euo pipefail
job="${1:-memo}"
set -a; . "$(dirname "$0")/../.env"; set +a
J=http://127.0.0.1:8099
A="admin:$JENKINS_ADMIN_PASSWORD"
cookies=$(mktemp); trap 'rm -f "$cookies"' EXIT

crumb=$(curl -sSf -c "$cookies" -u "$A" "$J/crumbIssuer/api/json" | python3 -c "import json, sys; print(json.load(sys.stdin)['crumb'])")
numero=$(curl -sSf -u "$A" "$J/job/$job/api/json?tree=nextBuildNumber" | python3 -c "import json, sys; print(json.load(sys.stdin)['nextBuildNumber'])")
curl -sSf -b "$cookies" -u "$A" -H "Jenkins-Crumb: $crumb" -X POST "$J/job/$job/build" > /dev/null
echo "build $job #$numero lancé" >&2

for _ in $(seq 200); do
  etat=$(curl -s -u "$A" "$J/job/$job/$numero/api/json?tree=result,building" || true)
  if grep -q '"building":false' <<< "$etat"; then
    python3 -c "import json, sys; print(json.loads(sys.argv[1])['result'])" "$etat"
    exit 0
  fi
  sleep 3
done
echo "le build #$numero ne s'est pas terminé à temps" >&2
exit 1
```

```bash
cd ~/memo-jenkins
mkdir -p outils && chmod +x outils/lancer.sh
docker compose restart jenkins     # puis attends « fully up and running »
./outils/lancer.sh memo
```

Ouvre le build dans l'interface : les étapes, la console horodatée, et l'onglet des résultats de tests.
