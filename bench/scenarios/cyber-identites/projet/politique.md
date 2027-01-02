# Politique d'accès de la Clinique Akwaba

## Arrivée

- Les ressources humaines envoient la demande au moins trois jours avant, avec la fonction et le responsable.
- L'informatique crée le compte avec `acces.py arrivee` : les rôles viennent de la matrice, jamais d'une copie du compte d'un collègue.
- Le mot de passe provisoire est remis en main propre. La personne le change, et inscrit sa deuxième preuve, à la première connexion.

## Changement de poste

- Le nouveau responsable demande les nouveaux droits ; l'ancien confirme la date de fin.
- Les anciens rôles sont retirés le même jour que les nouveaux sont donnés. Aucun cumul « pour dépanner ».

## Départ

- Les ressources humaines préviennent dès que la date est connue. Le compte est fermé à l'heure de fin du contrat, avec `acces.py depart`.
- En cas de départ conflictuel, la fermeture a lieu pendant l'entretien.
- Le compte désactivé est gardé un an pour relier les journaux à une personne, puis supprimé.

## Droits temporaires

- Personne n'a le rôle `admin-dossiers` en permanence. Il se demande, avec un motif, pour une heure au plus.
- Une autre personne approuve. Le compte doit avoir une deuxième preuve.
- `acces.py expirer` tourne chaque minute, et la direction relit le journal chaque mois.

## Compte de secours

- Un compte d'administration hors du circuit normal, pour une panne de la connexion unique. Son mot de passe est dans une enveloppe scellée, au coffre.
- Chaque usage déclenche une alerte à la direction. Il est essayé deux fois par an, et le mot de passe changé après chaque ouverture.
