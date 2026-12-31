---
title: Le contrôleur ne construit rien
points: 30
checks:
  - name: "Le contrôleur n'a aucun exécuteur"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/computer/(built-in)/api/json?tree=numExecutors" | python3 -c "import json, sys; print(json.load(sys.stdin)['numExecutors'])"
    expect:
      equals: "0"
  - name: "L'agent, lui, a ses exécuteurs (2)"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/computer/agent-python/api/json?tree=numExecutors" | python3 -c "import json, sys; print(json.load(sys.stdin)['numExecutors'])"
    expect:
      equals: "2"
  - name: "Le réglage est dans casc.yaml (il survit à une reconstruction)"
    run: |-
      grep -cE '^\s*numExecutors: 0\s*$' casc.yaml
    expect:
      equals: "1"
hints:
  - "numExecutors: 0 se place directement sous jenkins:, au même niveau que securityRealm."
---

Retire tout exécuteur au contrôleur, dans `casc.yaml`, et redémarre Jenkins :

```bash
cd ~/memo-jenkins
docker compose restart jenkins
set -a; . ./.env; set +a
curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/computer/api/json?tree=computer%5BdisplayName,numExecutors,offline%5D" | python3 -m json.tool
```

Dans l'interface, la colonne de gauche ne montre plus que l'agent `agent-python` comme lieu d'exécution.
