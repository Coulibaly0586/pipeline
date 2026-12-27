---
title: Initialiser et desceller
points: 40
checks:
  - name: "Le coffre est initialisé avec 3 parts, dont 2 suffisent"
    run: |-
      curl -s http://127.0.0.1:8200/v1/sys/seal-status | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['initialized'], d['n'], d['t'])"
    expect:
      equals: "True 3 2"
  - name: "Il est descellé"
    run: |-
      curl -s http://127.0.0.1:8200/v1/sys/seal-status | python3 -c "import json, sys; print(json.load(sys.stdin)['sealed'])"
    expect:
      equals: "False"
  - name: "init.json n'est lisible que par toi (600)"
    run: |-
      stat -c %a init.json
    expect:
      equals: "600"
  - name: "Le jeton root de init.json est valide"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/auth/token/lookup-self | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['policies'])"
    expect:
      equals: "['root']"
hints:
  - "Le descellement demande 2 parts différentes : la même part deux fois ne fait pas avancer la progression."
  - "Après docker compose restart vault, le coffre est de nouveau scellé : recommence les deux unseal."
---

L'initialisation, **une seule fois** dans la vie du coffre. Elle affiche les parts de la clé et le jeton root : on les garde dans `init.json`, lisible par toi seul.

```bash
umask 077                       # les fichiers créés ensuite ne sont lisibles que par toi
./vault operator init -key-shares=3 -key-threshold=2 -format=json > init.json
umask 022
python3 -m json.tool init.json
```

Le descellement, avec **deux** des trois parts :

```bash
part() { python3 -c "import json; print(json.load(open('init.json'))['unseal_keys_b64'][$1])"; }
./vault operator unseal "$(part 0)"     # Unseal Progress 1/2
./vault operator unseal "$(part 1)"     # Sealed false
```

Le jeton root, pour la suite de la session :

```bash
export VAULT_TOKEN=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])")
./vault token lookup
```

Vérifie maintenant ce qui se passe au redémarrage :

```bash
docker compose restart vault
./vault status | grep Sealed            # true : la clé maîtresse n'est qu'en mémoire
./vault operator unseal "$(part 1)"
./vault operator unseal "$(part 2)"     # n'importe quelles 2 parts sur 3
```

> 💡 Dans un nouveau terminal, `VAULT_TOKEN` et la fonction `part` n'existent plus : relance les deux lignes `export` et `part() …` depuis `~/memo-vault`.
