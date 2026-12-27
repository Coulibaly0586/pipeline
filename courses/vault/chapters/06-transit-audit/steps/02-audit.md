---
title: Le journal d'audit
points: 40
checks:
  - name: "Un périphérique d'audit écrit dans /vault/logs/audit.log (sur un volume)"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/sys/audit | python3 -c "import json, sys; d=json.load(sys.stdin)['data']; print(sorted((v['type'], v['options'].get('file_path')) for v in d.values()))"
    expect:
      contains: "('file', '/vault/logs/audit.log')"
  - name: "Le journal montre les lectures de secret/data/memo/config par AppRole (l'agent)"
    run: |-
      docker compose exec -T vault cat /vault/logs/audit.log | python3 -c "import json, sys; print(sum(1 for l in sys.stdin if (e := json.loads(l))['type'] == 'response' and e['request']['path'] == 'secret/data/memo/config' and e.get('auth', {}).get('display_name') == 'approle'))"
    expect:
      gt: 0
  - name: "La clé d'API actuelle n'apparaît nulle part en clair dans le journal"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); v=$(curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/data/memo/config | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['data']['api_cle'])"); [ -n "$v" ] && docker compose exec -T vault grep -c "$v" /vault/logs/audit.log || true
    expect:
      equals: "0"
  - name: "acces.txt résume qui a lu les secrets de Mémo"
    run: |-
      grep -c "approle" acces.txt
    expect:
      gt: 0
hints:
  - "Le chemin du journal est celui vu par le conteneur : /vault/logs, monté sur le volume vault_logs depuis le chapitre 1."
  - "Chaque requête donne deux lignes : type request, puis type response."
---

Active un journal d'audit dans un fichier. Le dossier `/vault/logs` est sur le volume `vault_logs` (chapitre 1) : le journal survit aux redémarrages.

```bash
cd ~/memo-vault
./vault audit enable file file_path=/vault/logs/audit.log
./vault audit list -detailed
```

L'agent relit les secrets de Mémo toutes les 10 secondes : attends un peu, puis regarde la dernière lecture.

```bash
sleep 15
docker compose exec -T vault tail -n 1 /vault/logs/audit.log | python3 -m json.tool | head -n 40
```

Repère `auth.display_name` (`approle` : c'est l'agent), `request.path`, `request.remote_address`, et dans la réponse, des valeurs `hmac-sha256:…` à la place des secrets.

Qui a lu quoi ? Un résumé, de toutes les réponses du journal, gardé dans `acces.txt` :

```bash
docker compose exec -T vault cat /vault/logs/audit.log | python3 -c "
import collections, json, sys
compte = collections.Counter()
for ligne in sys.stdin:
    e = json.loads(ligne)
    if e['type'] == 'response':
        compte[(e.get('auth', {}).get('display_name', '-'), e['request']['operation'], e['request']['path'])] += 1
for (qui, op, chemin), n in compte.most_common(10):
    print(f'{n:5}  {qui:12} {op:7} {chemin}')
" | tee acces.txt
```

Enfin, la preuve que le journal ne contient pas les secrets : la clé d'API actuelle n'y figure pas, mais son HMAC, oui.

```bash
cle=$(./vault kv get -field=api_cle secret/memo/config)
docker compose exec -T vault grep -c "$cle" /vault/logs/audit.log            # 0
empreinte=$(./vault write -field=hash sys/audit-hash/file input="$cle")
docker compose exec -T vault grep -c "$empreinte" /vault/logs/audit.log      # plusieurs
```

✔️ **Fin des chapitres.** Un coffre scellé, des secrets versionnés, des politiques au moindre privilège, des identités pour les applications, des secrets livrés sans code, des comptes qui expirent seuls, du chiffrement sans clé à gérer, et une trace de chaque accès. Reste le **projet final** : une nouvelle équipe arrive.
