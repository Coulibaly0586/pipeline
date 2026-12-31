---
title: Tout détruire, tout reconstruire
points: 50
checks:
  - name: "Jenkins a été reconstruit : son volume est plus récent que casc.yaml"
    run: |-
      v=$(docker volume inspect -f '{{.CreatedAt}}' "$(basename "$PWD")_jenkins_home" | cut -c1-19 | tr 'T' ' '); c=$(date -u -r casc.yaml '+%Y-%m-%d %H:%M:%S'); [[ "$v" > "$c" ]] && echo "reconstruit" || echo "volume du $v, casc.yaml du $c"
    expect:
      equals: "reconstruit"
  - name: "Les deux jobs, l'agent et les deux identifiants sont revenus"
    run: |-
      set -a; . ./.env; set +a; A="admin:$JENKINS_ADMIN_PASSWORD"; J=http://127.0.0.1:8099; j=$(curl -s -u "$A" "$J/api/json?tree=jobs%5Bname%5D" | python3 -c "import json, sys; print(' '.join(sorted(x['name'] for x in json.load(sys.stdin)['jobs'])))"); a=$(curl -s -u "$A" "$J/computer/agent-python/api/json?tree=offline" | python3 -c "import json, sys; print('agent' if not json.load(sys.stdin)['offline'] else 'sans agent')"); c=$(curl -s -u "$A" "$J/credentials/store/system/domain/_/api/json?tree=credentials%5Bid%5D" | python3 -c "import json, sys; print(' '.join(sorted(x['id'] for x in json.load(sys.stdin)['credentials'])))"); echo "$j | $a | $c"
    expect:
      equals: "memo memo-nuit | agent | agent-ssh memo-jeton"
  - name: "Un build vert après la reconstruction (l'historique est neuf)"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/api/json?tree=builds%5Bnumber,result%5D" | python3 -c "import json, sys; b = json.load(sys.stdin)['builds']; print('vert, historique neuf' if b and len(b) <= 5 and max(b, key=lambda x: x['number'])['result'] == 'SUCCESS' else b)"
    expect:
      equals: "vert, historique neuf"
hints:
  - "docker compose down (sans -v : le dépôt Git et ses commits doivent survivre), puis docker volume rm de jenkins_home seulement."
  - "Un identifiant ou un job manque ? Il avait été fait à la main : remets-le dans casc.yaml, et recommence la reconstruction."
---

Le moment de vérité : détruis l'état de Jenkins, et reconstruis-le depuis le code.

```bash
cd ~/memo-jenkins
docker compose down
docker volume rm "$(basename "$PWD")_jenkins_home"
docker compose up -d --build
# attends « fully up and running », puis :
./outils/lancer.sh memo
```

Le dépôt Git (volume `depot`) n'est pas touché : c'est le code. Seul l'état de Jenkins repart de zéro.
