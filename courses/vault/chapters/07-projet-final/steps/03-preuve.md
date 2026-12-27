---
title: La preuve par l'audit
points: 30
checks:
  - name: "Le journal montre la clé lue, un compte obtenu et une donnée chiffrée, par un jeton paie"
    run: |-
      docker compose exec -T vault cat /vault/logs/audit.log | python3 -c "import json, sys; vus={e['request']['path'] for l in sys.stdin if (e := json.loads(l))['type'] == 'response' and 'paie' in e.get('auth', {}).get('token_policies', []) and not e.get('error')}; print(sorted(vus & {'secret/data/paie/config', 'database/creds/paie-lecture', 'transit/encrypt/paie'}))"
    expect:
      equals: "['database/creds/paie-lecture', 'secret/data/paie/config', 'transit/encrypt/paie']"
  - name: "Ces jetons venaient d'une connexion AppRole"
    run: |-
      docker compose exec -T vault cat /vault/logs/audit.log | python3 -c "import json, sys; print(sum(1 for l in sys.stdin if (e := json.loads(l))['type'] == 'response' and e['request']['path'] == 'auth/approle/login' and 'paie' in (e.get('auth') or {}).get('token_policies', [])))"
    expect:
      gt: 0
  - name: "Le secret_id est bien à usage unique : une seconde connexion avec lui est refusée"
    run: |-
      python3 -c "import json; print(json.dumps({'role_id': open('paie/role_id').read().strip(), 'secret_id': open('paie/secret_id').read().strip()}))" | curl -s -X POST -d @- http://127.0.0.1:8200/v1/auth/approle/login | python3 -c "import json, sys; print('refusé' if json.load(sys.stdin).get('errors') else 'accepté')"
    expect:
      equals: "refusé"
  - name: "paie/numero-chiffre.txt est chiffré avec la clé paie"
    run: |-
      grep -cE '^vault:v[0-9]+:' paie/numero-chiffre.txt
    expect:
      equals: "1"
hints:
  - "Range le role_id et le secret_id de la Paie dans paie/ (600 pour le secret_id), comme ceux de Mémo dans agent/."
  - "Connecte-toi avec ce secret_id, puis utilise CE jeton (et non le jeton root) pour les trois opérations."
---

Joue l'application de la Paie, **avec son identité** :

1. génère un role_id et un secret_id pour le rôle `paie`, rangés dans `paie/role_id` et `paie/secret_id` ;
2. connecte-toi avec eux (une seule fois : le secret_id est à usage unique) ;
3. avec le jeton obtenu : lis `cle_banque`, demande un compte `paie-lecture`, et chiffre un numéro de compte (par exemple `FR76 3000 6000 0112 3456 7890 189`) dans `paie/numero-chiffre.txt`.

Le journal d'audit fait foi : les vérifications y cherchent les trois opérations, faites par un jeton qui porte la politique `paie`.

Une fois le projet validé, le corrigé s'affiche sous les étapes.
