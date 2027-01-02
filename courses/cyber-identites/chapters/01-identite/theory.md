## Trois questions différentes

| Étape | Question | À l'accueil de la clinique |
|---|---|---|
| **Identification** | qui dis-tu être ? | « Je suis le docteur Koné » |
| **Authentification** | peux-tu le prouver ? | le badge, avec la photo |
| **Autorisation** | as-tu le droit de faire cela ? | ce badge ouvre le bloc, pas la pharmacie |

On ajoute souvent une quatrième étape, la **traçabilité** : qui a fait quoi, et quand ?

Les confondre crée des failles. Une application qui vérifie que tu es connecté, mais pas que ce dossier te concerne, **authentifie** bien et **autorise** mal.

## Pourquoi commencer par là

Un attaquant qui possède un compte valide n'a rien à casser. Il entre par la porte, avec la clé, et ressemble à un employé dans les journaux. Voler un mot de passe, acheter un accès, retrouver un compte oublié : c'est souvent plus simple que d'exploiter une faille. On dit que **l'identité est le nouveau périmètre** : avec le télétravail et le cloud, le mur du bâtiment ne protège plus grand-chose.

## Une courte histoire

- **1961** : au MIT, le système CTSS est partagé entre plusieurs chercheurs. Fernando **Corbató** donne à chacun un mot de passe. L'année suivante, un étudiant imprime le fichier des mots de passe pour obtenir plus de temps de calcul.
- **1975** : Saltzer et Schroeder écrivent le principe du **moindre privilège** : chaque programme et chaque utilisateur travaille avec le minimum de droits nécessaires.
- **Années 1980-1990** : Kerberos, puis les annuaires **LDAP** : un seul endroit pour tous les comptes. Microsoft réunit les deux dans **Active Directory**, sorti avec Windows 2000.
- **1992** : Ferraiolo et Kuhn formalisent le contrôle d'accès par **rôles**.
- **2005** : **SAML 2.0**, la connexion unique entre entreprises. **2012** : **OAuth 2.0**. **2014** : **OpenID Connect**.
- **2019** : **WebAuthn** devient un standard du web, et ouvre la voie aux clés d'accès.

## La vie d'un compte

1. **Arrivée** : le compte est créé à partir du dossier du personnel, avec les droits de la fonction.
2. **Changement de poste** : on donne les nouveaux droits, **et on retire les anciens**. C'est l'étape oubliée : au bout de dix ans, certains ont les droits de toutes leurs fonctions.
3. **Départ** : le compte est désactivé **le jour même**, et les sessions ouvertes sont coupées.

On **désactive** avant de supprimer : les journaux et les documents restent reliés à quelqu'un.

## Les comptes qui posent problème

| Compte | Le risque |
|---|---|
| **orphelin** | personne derrière ; personne ne verra qu'un autre s'en sert |
| **dormant** | inutilisé depuis des mois : pourquoi le laisser ouvert ? |
| **partagé** | « accueil » : dans le journal, impossible de savoir qui a agi |
| **cumul** | la même personne peut commettre une fraude et la cacher |
| **excessif** | des droits sans rapport avec la fonction |
| **de service** | utilisé par un programme, souvent sans deuxième preuve et sans responsable |

La **revue des accès** les cherche régulièrement : tous les trimestres pour les comptes sensibles, par exemple. Elle compare deux listes qui devraient raconter la même histoire : les comptes, et le personnel.
