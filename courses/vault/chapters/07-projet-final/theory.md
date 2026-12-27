## La demande

L'équipe **Paie** arrive sur la plateforme. Son application a besoin :

1. d'une **clé bancaire** (`cle_banque`), rangée dans Vault ;
2. de **comptes PostgreSQL** en lecture seule, de 10 minutes (1 heure au plus), sur la base `memo` ;
3. de **chiffrer** les numéros de compte avant de les ranger, avec sa propre clé ;
4. d'une **identité** pour s'authentifier : des jetons de 15 minutes (1 heure au plus), et des secret_id à **usage unique**.

L'équipe Paie ne doit rien voir de Mémo, et Mémo rien de la Paie. Personne, à part un administrateur, ne peut tourner ni lire la clé de chiffrement.

## Ce qu'on attend

| Pièce | Nom |
|---|---|
| secret KV | `secret/paie/config`, avec la clé `cle_banque` |
| politique | `paie`, écrite dans `politiques/paie.hcl` |
| rôle AppRole | `paie` |
| rôle du moteur database | `paie-lecture`, sur la connexion `memo` |
| clé Transit | `paie` |

À la fin, l'application de la Paie (toi, avec son identité AppRole) lit sa clé, obtient un compte PostgreSQL et chiffre un numéro de compte : le journal d'audit doit montrer les trois, faits par un jeton qui porte la politique `paie`.

## Méthode

Tout ce qu'il faut a été vu dans les chapitres 2 à 6 : relis-les au besoin. Vérifie chaque droit **avant** de le confier (`vault token capabilities`), et essaie aussi ce qui doit être refusé.
