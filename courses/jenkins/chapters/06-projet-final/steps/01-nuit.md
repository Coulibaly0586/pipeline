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

Ajoute dans `casc.yaml` le job `memo-nuit` de la théorie (même dépôt, même `Jenkinsfile`, avec le déclencheur de nuit), puis **recharge** la configuration, sans redémarrer Jenkins :

```bash
cd ~/memo-jenkins
cat > outils/recharger.sh <<'EOF'
#!/usr/bin/env bash
# recharger.sh : réapplique casc.yaml à chaud (Configuration as Code > Reload existing configuration)
set -euo pipefail
set -a; . "$(dirname "$0")/../.env"; set +a
J=http://127.0.0.1:8099
A="admin:$JENKINS_ADMIN_PASSWORD"
cookies=$(mktemp); trap 'rm -f "$cookies"' EXIT
crumb=$(curl -sSf -c "$cookies" -u "$A" "$J/crumbIssuer/api/json" | python3 -c "import json, sys; print(json.load(sys.stdin)['crumb'])")
curl -sSf -o /dev/null -b "$cookies" -u "$A" -H "Jenkins-Crumb: $crumb" -X POST "$J/configuration-as-code/reload"
echo "casc.yaml rechargé"
EOF
chmod +x outils/recharger.sh
./outils/recharger.sh
./outils/lancer.sh memo-nuit
```

> ⚠️ Pourquoi pas `docker compose restart jenkins`, comme au chapitre 3 ? Au démarrage, Jenkins dresse la liste des jobs présents sur le disque **avant** que JCasC crée les nouveaux. Un job ajouté à côté d'un job existant est bien écrit sur le disque, mais n'apparaît qu'au redémarrage suivant. Le rechargement à chaud n'a pas ce problème, et ne coupe pas les builds en cours.
