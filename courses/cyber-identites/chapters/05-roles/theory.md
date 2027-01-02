## Une fois connecté, que peux-tu faire ?

La connexion est réussie, le jeton est bon. Il reste la question la plus oubliée : **a-t-on le droit ?** Dans le Top 10 de l'OWASP, le contrôle d'accès défaillant est classé **premier** des risques des applications web.

L'erreur la plus courante tient en une ligne : `/dossiers/D-101` est à toi, tu tapes `/dossiers/D-103`, et il s'affiche. On l'appelle **IDOR** : l'application fait confiance au numéro envoyé. Masquer un bouton dans la page ne change rien : l'attaquant parle directement à l'API.

## Quatre modèles

| Modèle | Le droit dépend… | Exemple |
|---|---|---|
| **ACL** | d'une liste par objet | les partages d'un dossier réseau |
| **RBAC** | du **rôle** | les médecins prescrivent |
| **ABAC** | d'**attributs** : personne, objet, contexte | le médecin **de ce patient**, connecté avec deux preuves |
| **ReBAC** | de **relations** entre objets | l'éditeur du dossier qui contient ce document |

En pratique, on part des rôles et on ajoute des conditions. C'est ce que tu vas écrire : rôle **et** condition sur le dossier.

Attention à l'**explosion des rôles** : `medecin-chirurgie-nuit-abidjan` signale qu'une condition a été transformée en rôle.

## Cinq principes

1. **Refus par défaut.** Ce qui n'est pas écrit est interdit. Une nouvelle route oubliée doit donner 403, pas tout montrer.
2. **Moindre privilège.** Les droits nécessaires, rien de plus, et pas plus longtemps.
3. **Séparation des tâches.** Celui qui prescrit ne délivre pas ; celui qui demande n'approuve pas. Une fraude demande alors deux complices.
4. **Un seul endroit.** Les règles dans un seul module, relu et testé. Dispersées dans cinquante fonctions, une finit par manquer.
5. **Échouer fermé.** Si la règle plante, on refuse.

## 401 ou 403 ?

- **401** : je ne sais pas qui tu es. Jeton absent, expiré ou faux.
- **403** : je sais qui tu es, et c'est non.
- **404** : parfois préféré à 403, pour ne pas révéler que l'objet existe.

## L'élévation progressive

Lire un rendez-vous et supprimer un dossier n'ont pas le même poids. Le champ `amr` du jeton dit quelles preuves ont été données : on peut exiger `otp` pour les actions sensibles seulement. C'est le **step-up** : on redemande une preuve au moment où elle compte, plutôt que dix fois par jour.
