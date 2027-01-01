---
title: Un test cassé, un build rouge
points: 35
checks:
  - name: "L'historique contient un build rouge (FAILURE), suivi d'un build vert"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/api/json?tree=builds%5Bnumber,result%5D" | python3 -c "import json, sys; b = [x['result'] for x in sorted(json.load(sys.stdin)['builds'], key=lambda x: x['number'])]; print('rouge puis vert' if 'FAILURE' in b and b[-1] == 'SUCCESS' and b.index('FAILURE') < len(b) - 1 else b)"
    expect:
      equals: "rouge puis vert"
  - name: "Le build rouge a donné son message d'échec, et n'a ni paquet, ni publication"
    run: |-
      set -a; . ./.env; set +a; n=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/lastFailedBuild/api/json?tree=number" | python3 -c "import json, sys; print(json.load(sys.stdin)['number'])"); c=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/$n/consoleText"); echo "message=$(grep -c 'ÉCHEC' <<< "$c") paquet=$(grep -c 'memo.tar.gz' <<< "$c")"
    expect:
      matches: '^message=[1-9][0-9]* paquet=0$'
  - name: "Le dernier build est vert, avec tous ses tests"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/lastBuild/testReport/api/json?tree=failCount,passCount" | python3 -c "import json, sys; d = json.load(sys.stdin); print('vert' if d['failCount'] == 0 and d['passCount'] > 0 else d)"
    expect:
      equals: "vert"
hints:
  - "Un test cassé à coup sûr : remplace une assertion par assert False, ou change une valeur attendue."
  - "Le message vient de post { failure { echo 'ÉCHEC : …' } }, au niveau du pipeline."
  - "Pour réparer : git revert HEAD, puis push et nouveau build."
---

Vérifie que la CI joue son rôle, **comme en vrai** :

1. ajoute à ton `Jenkinsfile` un bloc `post` (au niveau du pipeline) avec un message `ÉCHEC : …` en cas d'échec ;
2. casse volontairement un test, pousse, lance un build : il doit être **rouge**, avec ton message, et sans paquet ni publication ;
3. répare (`git revert`), pousse, relance : le build redevient **vert**.

```bash
cd ~/memo-jenkins
# … le bloc post, puis un test cassé
git -C memo commit -qam "Un test cassé (exprès)" && git -C memo push git://127.0.0.1:9418/memo.git main
./outils/lancer.sh memo        # FAILURE
git -C memo revert --no-edit HEAD && git -C memo push git://127.0.0.1:9418/memo.git main
./outils/lancer.sh memo        # SUCCESS
```
