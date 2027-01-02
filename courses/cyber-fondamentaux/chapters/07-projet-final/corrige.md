Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Les preuves sont prises avant toute correction : une faille fermée ne se démontre plus.
- Aucun secret dans l'audit : le mot de passe est masqué, et aucun patient n'y figure.
- Dans `config.json`, `mot_de_passe_hash` (sorti de `outils/hacher.py`) remplace `mot_de_passe`, `debug` et `export_public` passent à `false`, `essais_max` à 5, `entetes_securite` à `true`.
- Le résumé se lit sans connaissance technique ; les preuves rejouables sont dans les constats.
- « Ce qui reste à faire » dit aussi ce qui n'a pas été testé.

## Les fichiers

`audit/constats.csv` :

```
probleme,preuve,gravite,correction
"Mot de passe administrateur faible, écrit en clair","config/config.json : mot_de_passe vaut akw**** ; curl -d 'compte=admin&mot_de_passe=akw****' http://127.0.0.1:8040/connexion répond 200",critique,"le remplacer par une phrase longue, et n'en garder que l'empreinte scrypt"
"Essais de connexion illimités","for i in $(seq 20); do curl -s -d 'compte=test&mot_de_passe=x' http://127.0.0.1:8040/connexion; done : aucun blocage",elevee,"bloquer le compte une minute après cinq échecs (essais_max)"
"Page de debug accessible à tous, avec toute la configuration","curl http://127.0.0.1:8040/debug affiche le compte et le mot de passe",critique,"désactiver le réglage debug en production"
"En-têtes de sécurité absents","curl -i http://127.0.0.1:8040/ : ni X-Content-Type-Options, ni X-Frame-Options, ni Content-Security-Policy",faible,"activer le réglage entetes_securite"
```

`audit/rapport.md` :

```markdown
# Audit du site de rendez-vous de la Clinique Akwaba

Exercice réalisé dans un labo, sur une clinique fictive.

## Résumé pour la direction

Jusqu'à cet audit, n'importe qui pouvait obtenir la liste de vos 1 200 patients avec le motif de leur consultation, sans même connaître un mot de passe. C'est ce qui a rendu possible le vol de la nuit du 14 septembre.

Les cinq faiblesses trouvées sont corrigées et vérifiées, et le service aux patients n'a pas été interrompu. Trois décisions vous reviennent : financer une connexion avec un second facteur, placer une copie des sauvegardes hors du bâtiment, et désigner la personne qui suit la déclaration aux autorités et les questions des patients.

## Cadre du test

- Cible : le site de rendez-vous, 127.0.0.1:8040, et sa configuration, lue avec l'accord de la clinique.
- Autorisation : signée par Mme Aya Koné ; les dates figurent dans `cadre/autorisation.txt`.
- Exclus : la messagerie, hébergée par un prestataire, et tout déni de service.

## Constats

| Gravité | Problème | Preuve |
|---|---|---|
| critique | Export des patients public | `curl http://127.0.0.1:8040/export/patients.csv` répondait 200 sans identifiants |
| critique | Page de debug ouverte à tous | `curl http://127.0.0.1:8040/debug` affichait le compte et son mot de passe |
| critique | Mot de passe administrateur faible et en clair | trouvé par l'attaquant après 212 échecs |
| élevée | Essais de connexion illimités | vingt échecs de suite sans blocage |
| faible | En-têtes de sécurité absents | `curl -i http://127.0.0.1:8040/` |

## Corrections vérifiées

| Correction | Vérification |
|---|---|
| export protégé | 401 sans identifiants, 1 201 lignes avec |
| debug désactivé | la page répond 404 |
| nouveau mot de passe, seule son empreinte est stockée | l'ancien est refusé |
| cinq essais, puis une minute de blocage | le sixième échec répond 429 |
| trois en-têtes de protection | présents sur l'accueil |

Après chaque correction, l'accueil et l'agenda (36 rendez-vous) répondaient toujours.

## Ce qui reste à faire

- Ajouter un second facteur : le blocage par compte peut servir à gêner l'accueil.
- Chiffrer les échanges (HTTPS) avant toute mise en ligne.
- Envoyer les journaux ailleurs, et alerter au-delà de vingt échecs.
- Sortir une copie des sauvegardes du serveur, et tester une restauration chaque mois.
- Non testés : la messagerie, le réseau interne, les postes de travail, le code de l'application.
```
