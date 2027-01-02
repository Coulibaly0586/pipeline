# Le laboratoire d'identités de la Clinique Akwaba

Le projet de départ du cours « Identités et accès ». La clinique, ses employés et ses patients sont inventés, et les mots de passe du dossier `donnees/` ne servent qu'ici.

| Élément | Rôle | Adresse |
|---|---|---|
| `keycloak` | l'annuaire et le serveur de connexion | http://127.0.0.1:8046 |
| `api` | les dossiers des patients ; appelle ton `jeton.py` et ton `droits.py` | aucune : réseau du laboratoire seulement |
| `decision` | le point de décision ; appelle ton `acces_zt.py` | aucune |
| `proxy` | la porte d'entrée, en TLS, avec certificat de poste | https://127.0.0.1:8047 |
| `bastion` | le serveur d'administration, en SSH par certificat | aucune |

- `./labo COMMANDE` lance une commande dans l'atelier, sans réseau.
- `./enligne COMMANDE` fait la même chose, raccordé au laboratoire.

Rien n'écoute hors de ta machine. Tout arrêter et tout effacer : `docker compose down`.
