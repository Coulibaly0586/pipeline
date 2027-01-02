---
title: Rendre chaque essai coûteux
points: 45
checks:
  - name: "L'empreinte utilise Argon2id avec les réglages demandés"
    run: |-
      python3 -c "import json; print(all(h.startswith('\$argon2id\$v=19\$m=19456,t=2,p=1\$') for h in json.load(open('comptes.json')).values()))"
    expect:
      equals: "True"
  - name: "Le bon mot de passe passe, un mauvais est refusé, et deux comptes identiques n'ont pas la même empreinte"
    run: |-
      ./labo sh -c 'm="un parapluie dans la savane"; for c in a b; do printf %s "$m" | python comptes.py creer $c /tmp/c.json > /dev/null; done
      printf %s "$m" | python comptes.py verifier a /tmp/c.json; printf %s "un parapluie dans la lagune" | python comptes.py verifier a /tmp/c.json 2> /dev/null || echo non
      python -c "import json; c = json.load(open(\"/tmp/c.json\")); print(c[\"a\"] != c[\"b\"])"' | xargs
    expect:
      equals: "bienvenue non True"
  - name: "Trop court ou trop connu : refusé à la création"
    run: |-
      ./labo sh -c 'for m in "x8#Lk!29v" princesse20252025; do printf %s "$m" | python comptes.py creer z /tmp/z.json 2>&1; done' | tr '\n' '|'
    expect:
      equals: "REFUSÉ : trop court|REFUSÉ : trop connu|"
  - name: "La différence de vitesse est mesurée dans fuite/vitesse.txt"
    run: |-
      grep -cE '^(MD5|Argon2id) +: +[0-9 ]+ essais' fuite/vitesse.txt
    expect:
      equals: "2"
hints:
  - "argon = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)"
  - "argon.verify(empreinte, mot) lève une exception quand le mot de passe est faux : elle est déjà gérée plus bas."
  - "Le mot de passe arrive par l'entrée standard, pas en argument : les arguments se voient dans la liste des processus."
---

Mesure d'abord l'écart sur ta machine :

```bash
cd ~/crypto-akwaba
./labo python outils/vitesse.py | tee fuite/vitesse.txt
```

Sur la machine de l'auteur, un cœur essaie 1,4 million de MD5 par seconde, et 42 Argon2id. L'attaque de l'étape précédente, qui prenait une fraction de seconde, prendrait des minutes, **et il faudrait la recommencer pour chaque compte**, à cause du sel.

Complète `comptes.py` :

```python
"""Les comptes de la clinique, avec Argon2id.

    printf '%s' 'mot de passe' | ./labo python comptes.py creer    COMPTE FICHIER.json
    printf '%s' 'mot de passe' | ./labo python comptes.py verifier COMPTE FICHIER.json
"""
import json
import sys
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# Le minimum conseillé par l'OWASP : 19 Mio de mémoire, 2 passages, 1 fil
# à toi : argon : un PasswordHasher avec time_cost=2, memory_cost=19456, parallelism=1
CONNUS = set(Path("fuite/mots.txt").read_text().split())


def refus(mot: str) -> str | None:
    """Pourquoi refuser ce mot de passe, ou None s'il convient."""
    # à toi : refuse moins de 14 caractères : return "trop court"
    if mot.lower().rstrip("0123456789") in CONNUS:
        return "trop connu"
    return None


action, compte, fichier = sys.argv[1], sys.argv[2], Path(sys.argv[3])
mot = sys.stdin.read()
comptes = json.loads(fichier.read_text()) if fichier.exists() else {}
if action == "creer":
    if raison := refus(mot):
        sys.exit(f"REFUSÉ : {raison}")
    comptes[compte] = argon.hash(mot)
    fichier.write_text(json.dumps(comptes, indent=1))
    print("compte créé")
else:
    try:
        # à toi : vérifie mot contre l'empreinte du compte, avec argon.verify(empreinte, mot)
        print("bienvenue")
    except (KeyError, VerifyMismatchError):
        sys.exit("REFUSÉ : compte ou mot de passe incorrect")
```

Crée ton compte, avec une phrase que tu n'utilises nulle part ailleurs. `read -rs` la lit sans l'afficher, et sans la laisser dans l'historique :

```bash
cd ~/crypto-akwaba
read -rs -p "Mot de passe : " MDP; echo
printf '%s' "$MDP" | ./labo python comptes.py creer moi comptes.json
printf '%s' "$MDP" | ./labo python comptes.py verifier moi comptes.json
unset MDP; cat comptes.json
```

L'empreinte contient tout ce qu'il faut pour vérifier : l'algorithme, ses réglages, le sel, le résultat.

Lis aussi le message d'erreur du programme : « compte **ou** mot de passe incorrect ». Dire lequel des deux est faux offrirait à l'attaquant la liste des comptes qui existent.
