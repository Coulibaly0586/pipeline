## Le besoin

La clinique ouvre un second site. Jusqu'ici, Mariam créait les comptes à la main dans la console, et on l'appelait pour les départs, quand on y pensait. La direction te demande un outil et des règles :

- une **arrivée** donne exactement les droits de la fonction ;
- un **départ** ferme tout, tout de suite ;
- les droits d'administration se **demandent**, sont approuvés par quelqu'un d'autre, et **expirent** ;
- une **revue** compare l'annuaire et le personnel, à tout moment.

## Le compte de ton programme

Un script qui gère les comptes est lui-même un compte à privilèges. Ici, c'est `gestion-acces`, un **compte de service** : il peut gérer les utilisateurs du domaine `akwaba`, et ne peut ni changer les réglages du domaine, ni voir les applications. N'utilise surtout pas `admin`.

`outils/annuaire.py` s'occupe de la connexion. Les appels utiles de l'API de Keycloak :

| Appel | Effet |
|---|---|
| `GET /users?exact=true&username=awa` | une **liste** de zéro ou un compte |
| `POST /users` | créer |
| `PUT /users/ID` | modifier : renvoie tout l'objet, avec `enabled` changé |
| `POST /users/ID/logout` | couper ses sessions |
| `GET`, `POST`, `DELETE /users/ID/role-mappings/realm` | lire, donner, retirer des rôles (une liste d'objets rôle) |
| `GET /roles/NOM` | l'objet d'un rôle |
| `GET /users/ID/credentials` | les preuves enregistrées : `password`, `otp`, `webauthn` |

## L'ordre compte

- **Départ** : désactiver, **puis** couper les sessions, puis retirer les rôles. Dans l'autre ordre, la personne peut se reconnecter entre deux.
- **Élévation** : écrire au journal **avant** de donner le droit. Si le programme s'arrête entre les deux, on retire un droit qui n'existe pas ; dans l'autre ordre, un droit d'administrateur reste sans que personne le sache.

## Ce que cet outil ne couvre pas

- Un jeton d'accès déjà émis reste valable jusqu'à son échéance : cinq minutes ici. L'API ne demande rien à Keycloak. C'est le prix des jetons signés, et la raison de les garder courts.
- Les applications qui ne passent pas par Keycloak ont leurs propres comptes. Il faut les connaître : c'est l'inventaire.
- L'outil fait confiance au nom de l'approbateur. En production, celui-ci approuve en étant connecté lui-même.

Dans une grande entreprise, le logiciel des ressources humaines déclenche tout cela, souvent par le protocole **SCIM**, et des outils dédiés gèrent les élévations. Tu sauras ce qu'ils doivent garantir.
