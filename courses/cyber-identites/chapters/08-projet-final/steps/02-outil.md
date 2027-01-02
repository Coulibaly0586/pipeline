---
title: L'outil
points: 50
checks:
  - name: "arrivee : le rôle de la fonction, un mot de passe à changer, la MFA à inscrire ; une fonction inconnue est refusée"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp acces.py "$t/"
      ./enligne python outils/essai_acces.py "$t" arrivee
    expect:
      equals: "roles=accueil actions=CONFIGURE_TOTP,UPDATE_PASSWORD fonction inconnue=refusée"
  - name: "depart : compte désactivé, rôles retirés, session ouverte coupée"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp acces.py "$t/"
      ./enligne python outils/essai_acces.py "$t" depart
    expect:
      equals: "compte désactivé, 0 rôle, session coupée"
  - name: "elever : pas pour soi-même, pas trop long, pas sans motif, pas sans deuxième preuve ; sinon, oui"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp acces.py "$t/"
      ./enligne python outils/essai_acces.py "$t" elever
    expect:
      equals: "4 refus, puis élevée"
  - name: "expirer : rien avant l'heure, le droit retiré après, et les autres rôles gardés"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp acces.py "$t/"
      ./enligne python outils/essai_acces.py "$t" expirer
    expect:
      equals: "oui oui non medecin=gardé"
  - name: "revue : le compte sans personne et le rôle hors matrice, et rien d'autre"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp acces.py "$t/"
      ./enligne python outils/essai_acces.py "$t" revue
    expect:
      equals: "juste"
  - name: "Aucun mot de passe ni secret dans ton programme"
    run: |-
      grep -ciE 'labo-(gestion|admin)|mot-de-passe-du-labo' acces.py
    expect:
      equals: "0"
hints:
  - "r = a.appeler(\"GET\", \"/users?exact=true&username=\" + compte) rend une liste : vide si le compte n'existe pas."
  - "Mot de passe provisoire : secrets.token_urlsafe(18), avec \"temporary\": True. Actions demandées : \"requiredActions\": [\"UPDATE_PASSWORD\", \"CONFIGURE_TOTP\"]."
  - "Deuxième preuve : cherche otp ou webauthn dans /users/ID/credentials."
  - "expirer : relis le journal. Une ligne elever ouvre, une ligne expirer ou depart ferme ; retire ce qui est ouvert et dont la fin est passée."
  - "revue : ignore les rôles dont le nom commence par default-roles-, et les comptes désactivés."
  - "Un essai interrompu a laissé le rôle à Awa ? Retire admin-dossiers dans la console (Users, awa, Role mapping)."
---

**À toi** : écris `acces.py`, lancé depuis l'atelier raccordé.

```text
./enligne python acces.py arrivee  COMPTE PRENOM NOM FONCTION
./enligne python acces.py depart   COMPTE
./enligne python acces.py elever   COMPTE APPROBATEUR MINUTES MOTIF
./enligne python acces.py expirer  [INSTANT]
./enligne python acces.py revue
```

Le contrat :

- **arrivee** : crée le compte, avec les rôles de `acces/matrice.csv`, un mot de passe provisoire aléatoire, et l'obligation d'inscrire une deuxième preuve. Adresse : `COMPTE@clinique-akwaba.example`. Une fonction absente de la matrice est refusée **avant** de créer quoi que ce soit ;
- **depart** : désactive, coupe les sessions, retire les rôles ;
- **elever** : donne `admin-dossiers` pour 1 à 60 minutes. L'approbateur est une autre personne, le motif a au moins 10 caractères, et le compte possède une deuxième preuve ;
- **expirer** : retire les élévations terminées. `INSTANT`, au format `2027-01-02T15:04:05+00:00`, remplace l'heure actuelle ;
- **revue** : une ligne par écart, `compte,orphelin` (compte actif dont la personne n'est pas présente dans `acces/personnel.csv`) ou `compte,ROLE` (rôle hors matrice) ;
- chaque changement est ajouté à `acces/journal.jsonl` ; un refus commence par `REFUSÉ` sur la sortie d'erreur, avec un code différent de 0.

Pour démarrer :

```python
from annuaire import Annuaire
a = Annuaire()
print([u["username"] for u in a.appeler("GET", "/users")])
```

Les vérifications créent un compte d'essai, puis le suppriment. Elles travaillent avec une copie de ton programme : ton journal n'est pas touché.
