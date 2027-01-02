## Une connexion pour toutes les applications

Dix applications, dix mots de passe, dix endroits où oublier un départ. Avec la **connexion unique** (SSO), une seule application connaît les mots de passe : le **fournisseur d'identité**. Les autres lui envoient leurs utilisateurs, et reçoivent une attestation signée.

On gagne la MFA partout d'un coup, et un seul compte à fermer au départ. Le revers : ce serveur devient **la cible la plus précieuse** de l'entreprise.

## Trois standards à ne pas confondre

| | Il répond à | Format | On le trouve |
|---|---|---|---|
| **OAuth 2.0** | « cette application peut-elle agir en ton nom ? » | jeton d'accès | API, « autoriser l'accès à ton agenda » |
| **OpenID Connect** (OIDC) | « qui vient de se connecter ? » | jeton d'identité (JWT) | applications web et mobiles récentes |
| **SAML 2.0** | la même question | document XML signé | logiciels d'entreprise, depuis 2005 |

OIDC est une couche au-dessus d'OAuth 2.0. OAuth seul **n'authentifie pas** : un jeton d'accès dit ce que l'application peut faire, pas que l'utilisateur est devant l'écran.

## Le flux « code d'autorisation » avec PKCE

1. L'application invente un secret, le **vérificateur**, et en garde l'original. Elle envoie ton navigateur chez le fournisseur avec son **empreinte**, et un **état** aléatoire.
2. Tu te connectes **chez le fournisseur**. L'application ne voit jamais ton mot de passe.
3. Le navigateur revient avec un **code** à usage unique, et le même état.
4. L'application échange le code **et le vérificateur** contre les jetons, directement avec le serveur.

- **PKCE** : un code volé en route est inutile sans le vérificateur.
- **state** : le retour répond bien à une demande de **cette** application. Sinon, un attaquant pourrait te connecter à **son** compte sans que tu le remarques.
- **Adresse de retour exacte**, enregistrée à l'avance : sinon le code part chez l'attaquant.

Les vieux flux « implicite » et « mot de passe » sont à bannir : la **RFC 9700**, qui réunit les bonnes pratiques de sécurité d'OAuth 2.0, le dit. OAuth 2.1 rassemble tout cela, mais c'est encore un projet de norme au moment où ce cours est écrit.

## Les jetons

- **Jeton d'accès** : pour l'API. Court : cinq minutes ici.
- **Jeton d'identité** : pour l'application qui a demandé la connexion. **Jamais pour une API.**
- **Jeton de renouvellement** (*refresh token*) : pour obtenir un nouveau jeton d'accès. Long, donc précieux.

Un JWT est **signé, pas chiffré** : n'importe qui peut lire son contenu. Un jeton volé fonctionne jusqu'à son échéance ; on le garde donc court, et hors des journaux et des adresses.

## Vérifier un jeton

| On vérifie | Sinon |
|---|---|
| la **signature**, avec la clé publique du fournisseur | n'importe qui fabrique un jeton |
| l'**algorithme**, fixé par nous et non lu dans le jeton | `alg: none`, ou la clé publique utilisée comme secret HMAC |
| l'**émetteur** (`iss`) | un autre serveur signe pour le nôtre |
| le **destinataire** (`aud`) | le jeton d'une autre application ouvre la nôtre |
| l'**échéance** (`exp`) | un jeton volé sert pour toujours |

## Et SAML ?

Le principe est le même : le fournisseur renvoie une **assertion** XML signée, et l'application vérifie la signature, le destinataire (*audience*), la durée, et qu'elle répond à sa demande. Le piège classique vient du XML : vérifier la signature d'une partie du document, puis lire le nom dans **une autre** partie, ajoutée par l'attaquant (*signature wrapping*). On utilise une bibliothèque maintenue, toujours.

En 2020, lors de l'attaque liée à SolarWinds, les intrus ont volé la **clé de signature** SAML de certaines victimes. Ils pouvaient fabriquer l'identité de n'importe qui, MFA comprise. La clé du fournisseur se protège comme celle d'une autorité de certification.
