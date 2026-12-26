---
title: Une modification, un seul rechargement
points: 35
checks:
  - name: "nginx n'affiche plus sa version (server_tokens off)"
    run: |-
      curl -sI http://127.0.0.1:8081/ | grep -i "^server:" | tr -d '\r'
    expect:
      matches: "(?i)^server: nginx$"
  - name: "Relancé, le playbook ne change rien et ne recharge pas nginx"
    run: |-
      out=$(ansible-playbook site.yml --check 2> /dev/null); t=$(grep -cE '^\S+\s+: ok=' <<< "$out"); p=$(grep -cE '^\S+\s+: ok=.*changed=0 .*failed=0' <<< "$out"); echo "$p/$t $(grep -c 'RUNNING HANDLER' <<< "$out")"
    expect:
      matches: "^([2-9])/\\1 0$"
hints:
  - "server_tokens se place dans le bloc server { … } du template."
---

nginx affiche sa version dans l'en-tête `Server` : une information utile à un attaquant. Dans `templates/memo-nginx.conf.j2`, ajoute sous `index index.html;` :

```nginx
    server_tokens off;
```

Prévisualise, puis applique :

```bash
ansible-playbook site.yml --check --diff    # la ligne ajoutée, et « RUNNING HANDLER » annoncé
ansible-playbook site.yml                   # le template change : nginx est vérifié puis rechargé
curl -sI http://127.0.0.1:8081/ | grep -i server
```

Relance encore : le template ne change plus, **aucun handler** ne tourne.

```bash
ansible-playbook site.yml
```
