---
title: Se connecter, et voir ce que Docker garde de ton mot de passe
points: 35
checks:
  - name: "docker login a enregistré des identifiants pour localhost:5000"
    run: |-
      python3 -c "import json, os; c = json.load(open(os.path.expanduser('~/.docker/config.json'))); print('localhost:5000' in c.get('auths', {}))"
    expect:
      equals: "True"
  - name: "Avec ces identifiants, le catalogue est accessible"
    run: |-
      CRED=$(python3 -c "import json, os, base64; c = json.load(open(os.path.expanduser('~/.docker/config.json'))); print(base64.b64decode(c['auths']['localhost:5000']['auth']).decode())")
      curl -s -u "$CRED" http://localhost:5000/v2/_catalog
    expect:
      exit_code: 0
      contains: "nourri-nextjs"
hints:
  - "Si tu utilises un credential helper (credsStore), le mot de passe n'est plus dans config.json : la 2e vérification ne peut pas le relire. C'est justement le but d'un helper."
---

```bash
echo 'MotDePasse!2025' | docker login localhost:5000 -u nourri --password-stdin
docker push localhost:5000/nourri-nextjs:1.0.0             # OK
```

Regarde maintenant ce que Docker a gardé :

```bash
cat ~/.docker/config.json          # "auth": "bm91cnJp…"  : du base64, pas du chiffrement
echo "<la valeur auth>" | base64 -d   # 😱 nourri:MotDePasse!2025
```

C'est d'ailleurs exactement ce que fait la 2e vérification de cette étape : elle relit ton mot de passe dans ce fichier. N'importe quel programme lancé avec ton compte peut en faire autant. Sur un poste partagé ou un serveur de CI, utilise un credential helper.
