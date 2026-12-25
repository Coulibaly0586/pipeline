---
title: Comprendre umask avec un fichier secret
points: 20
checks:
  - name: "config/secret.env n'est lisible que par toi (600)"
    run: |-
      stat -c '%a' config/secret.env
    expect:
      equals: "600"
  - name: "Il contient la clé d'API de Mémo"
    run: |-
      grep -Eq '^MEMO_API_KEY=[A-Za-z0-9+/=]{20,}$' config/secret.env
hints:
  - "Le sous-shell (umask 077; …) ne change le umask que pour lui-même : ton terminal garde son umask habituel."
---

Avec le `umask` habituel (`022`), un nouveau fichier est en `644` : **lisible par tous**. Pour un secret, on le crée directement fermé :

```bash
cd ~/serveur
umask                                         # 0022 en général
(umask 077; echo "MEMO_API_KEY=$(openssl rand -base64 24)" > config/secret.env)
ls -l config/secret.env                       # -rw------- : 600
```

Créer le fichier **puis** faire `chmod 600` laisse une fenêtre pendant laquelle il est lisible par tous. Avec `umask 077`, il naît protégé.
