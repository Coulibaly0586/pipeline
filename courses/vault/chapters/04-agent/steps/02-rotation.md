---
title: Une rotation sans redémarrage
points: 35
checks:
  - name: "rotation.txt montre deux clés différentes, avant et après"
    run: |-
      python3 -c "import re; print(len(set(re.findall(r'MEMO_API_CLE=(\w+)', open('rotation.txt').read()))))"
    expect:
      gt: 1
  - name: "rendu/memo.env suit la valeur actuelle de Vault"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/data/memo/config | python3 -c "import json, sys; d=json.load(sys.stdin)['data']['data']; print(f'MEMO_API_CLE={d[\"api_cle\"]}' in open('rendu/memo.env').read().split())"
    expect:
      equals: "True"
  - name: "L'agent n'a pas été redémarré pour ça"
    run: |-
      docker inspect -f '{{.RestartCount}}' "$(docker compose ps -q agent)"
    expect:
      equals: "0"
hints:
  - "L'agent relit les secrets toutes les 10 secondes : attends un peu avant le second cat."
---

La clé d'API change dans Vault. Personne ne touche à l'agent ni au fichier :

```bash
cd ~/memo-vault
grep MEMO_API_CLE rendu/memo.env | tee rotation.txt
./vault kv patch secret/memo/config api_cle="$(openssl rand -hex 16)"
sleep 15
grep MEMO_API_CLE rendu/memo.env | tee -a rotation.txt
```

Les deux lignes de `rotation.txt` diffèrent : la nouvelle clé est arrivée seule. Pour qu'une application la prenne en compte sans redémarrer, on ajouterait au bloc `template` une `command` qui la recharge (par exemple `systemctl reload memo` sur un serveur), ou on utiliserait le mode `exec` de l'agent.

> 💡 La rotation d'une clé d'API se fait souvent en deux temps : la nouvelle clé est acceptée **avant** que l'ancienne ne soit retirée, pour que les clients qui ont encore l'ancienne ne tombent pas en erreur pendant la transition.
