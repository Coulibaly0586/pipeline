---
title: Fermé aux anonymes, configuré par le code
points: 40
checks:
  - name: "Un visiteur anonyme est refusé"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8099/api/json
    expect:
      equals: "403"
  - name: "admin se connecte avec le mot de passe de .env, et pas avec un autre"
    run: |-
      set -a; . ./.env; set +a; echo "$(curl -s -o /dev/null -w '%{http_code}' -u "admin:$JENKINS_ADMIN_PASSWORD" http://127.0.0.1:8099/api/json) $(curl -s -o /dev/null -w '%{http_code}' -u admin:faux http://127.0.0.1:8099/api/json)"
    expect:
      equals: "200 401"
  - name: "Le message d'accueil vient de casc.yaml"
    run: |-
      set -a; . ./.env; set +a; curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/api/json?tree=description" | python3 -c "import json, sys; print(json.load(sys.stdin)['description'] or 'aucun')"
    expect:
      contains: "en code"
  - name: "Le mot de passe n'est pas dans casc.yaml"
    run: |-
      set -a; . ./.env; set +a; grep -c "$JENKINS_ADMIN_PASSWORD" casc.yaml; grep -c 'JENKINS_ADMIN_PASSWORD' casc.yaml
    expect:
      matches: '^0\n1$'
hints:
  - "Un changement de casc.yaml s'applique au redémarrage : docker compose restart jenkins."
  - "Le message d'accueil (systemMessage) est la description de Jenkins dans l'API."
---

Vérifie que la configuration de `casc.yaml` est bien appliquée :

- un visiteur **anonyme** ne voit rien (pas de lecture anonyme, pas d'inscription) ;
- `admin` se connecte avec le mot de passe de `.env`, qui n'apparaît **jamais** dans `casc.yaml` ;
- le message d'accueil (`systemMessage`) contient « en code ».

```bash
cd ~/memo-jenkins
set -a; . ./.env; set +a
curl -s -o /dev/null -w "anonyme : %{http_code}\n" http://127.0.0.1:8099/api/json
curl -s -u "admin:$JENKINS_ADMIN_PASSWORD" "http://127.0.0.1:8099/api/json?tree=description"
```

Ouvre aussi http://127.0.0.1:8099 dans ton navigateur : aucun assistant d'installation, la page de connexion directement.
