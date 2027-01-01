---
title: Le jeton de publication
points: 80
checks:
  - name: "L'identifiant memo-jeton existe dans Jenkins"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/credentials/store/system/domain/_/api/json?tree=credentials%5Bid%5D" | python3 -c "import json, sys; print(sum(c['id'] == 'memo-jeton' for c in json.load(sys.stdin)['credentials']))"
    expect:
      equals: "1"
  - name: "Sa valeur est dans .env, ni dans casc.yaml, ni dans le dépôt de Mémo"
    run: |-
      set -a; . ./.env; set +a; [ -n "$MEMO_JETON" ] && echo "$(grep -c "$MEMO_JETON" casc.yaml) $(git -C memo grep -c "$MEMO_JETON" HEAD 2> /dev/null | wc -l)"
    expect:
      equals: "0 0"
  - name: "Le dernier build est vert, et il a une étape Publier"
    run: |-
      set -a; . ./.env; set +a; r=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/job/memo/lastBuild/api/json?tree=result" | python3 -c "import json, sys; print(json.load(sys.stdin)['result'])"); p=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo/lastBuild/consoleText | grep -c '(Publier)'); echo "$r $p"
    expect:
      matches: '^SUCCESS [1-9]'
  - name: "Le jeton est utilisé, mais masqué dans la console (****), jamais en clair"
    run: |-
      set -a; . ./.env; set +a; c=$(curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/job/memo/lastBuild/consoleText); echo "masqué=$(grep -c '\*\*\*\*' <<< "$c") en_clair=$(grep -c "$MEMO_JETON" <<< "$c")"
    expect:
      matches: '^masqué=[1-9][0-9]* en_clair=0$'
hints:
  - "La variable doit arriver dans le conteneur Jenkins : MEMO_JETON: ${MEMO_JETON:?…} dans l'environnement du service jenkins."
  - "Dans le Jenkinsfile : sh 'echo \"publication avec le jeton $JETON\"' (guillemets simples autour) : la console affichera ****."
  - "Un changement de casc.yaml ou de compose.yaml : docker compose up -d (recrée Jenkins avec la nouvelle variable)."
---

Donne au pipeline le jeton de publication de l'équipe :

1. un secret dans `.env` (`MEMO_JETON`), transmis au conteneur Jenkins ;
2. l'identifiant `memo-jeton` (type `string`) dans `casc.yaml` ;
3. une étape `Publier` dans le `Jenkinsfile`, après les tests, qui utilise le jeton avec `withCredentials` et l'affiche dans une commande (pour vérifier le masquage) ;
4. pousse, puis lance un build.

```bash
cd ~/memo-jenkins
echo "MEMO_JETON=$(openssl rand -hex 20)" >> .env
docker compose up -d
# … casc.yaml, Jenkinsfile, puis :
git -C memo commit -qam "Étape Publier, avec le jeton" && git -C memo push git://127.0.0.1:9418/memo.git main
./outils/lancer.sh memo
```

Lis la console du build : la commande affiche `publication avec le jeton ****`.
