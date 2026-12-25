---
title: Générer la paire de clés
points: 20
checks:
  - name: "La clé privée et la clé publique existent"
    run: |-
      test -f ~/cosign/cosign.key && test -f ~/cosign/cosign.pub
  - name: "La clé privée n'est lisible que par toi (droits 600)"
    run: |-
      stat -c %a ~/cosign/cosign.key
    expect:
      equals: "600"
hints:
  - "Le mot de passe demandé protège cosign.key : sans lui, la clé volée est inutilisable."
---

```bash
mkdir -p ~/cosign && cd ~/cosign
cosign generate-key-pair            # demande un mot de passe → cosign.key + cosign.pub
ls -l                               # cosign.key doit être en -rw------- (600)
```

`cosign.key` ne doit jamais quitter ton poste ou ton serveur de CI. `cosign.pub`, elle, peut être publiée partout : elle ne permet que de vérifier.
