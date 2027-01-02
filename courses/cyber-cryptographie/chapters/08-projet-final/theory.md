## Le besoin

Chaque soir, la Clinique Akwaba envoie des dossiers au laboratoire Lagune, par une plateforme d'échange **en laquelle personne n'a confiance**. Un opérateur curieux, ou un pirate, peut y lire, modifier, supprimer, recopier et remettre des fichiers.

Tu conçois et programmes cet échange, avec les pièces des chapitres précédents.

## Partir des menaces, pas des outils

| L'attaquant… | Il faut donc… |
|---|---|
| lit les colis | que seul Lagune puisse les ouvrir |
| fabrique un faux colis au nom d'Akwaba | que Lagune vérifie l'auteur |
| remet le colis d'hier | que Lagune reconnaisse un ancien envoi |
| (Lagune elle-même) renvoie le colis signé à un autre laboratoire, comme s'il lui était destiné | que le destinataire soit écrit **dans** ce qui est signé |

Le dernier cas surprend. Une signature dit « Akwaba a écrit ceci », pas « à toi ». Sans destinataire dans le message, elle se détourne.

## L'ordre des opérations

Le plus simple à bien faire ici est de **signer, puis chiffrer** : la signature voyage dans l'enveloppe, et l'opérateur ne sait même pas qui écrit. On signe **tout** : le contenu, l'expéditeur, le destinataire, le numéro. À la réception, on ouvre, on **vérifie**, et seulement ensuite on lit.

## Ce que cet échange ne couvre pas

- une plateforme qui **supprime** un colis : Lagune voit un trou dans les numéros, mais ne récupère rien ;
- une machine compromise chez Akwaba ou chez Lagune ;
- le **vol de la clé privée** de Lagune : tous les anciens colis s'ouvriraient. Il n'y a pas de confidentialité persistante ici, à la différence de TLS. Changer régulièrement cette clé, et détruire l'ancienne, limite les dégâts ;
- l'ordinateur quantique : relis le chapitre 7, et la durée de vie d'un dossier médical.

Dans une vraie entreprise, on prendrait un outil existant (`age`, un échange en TLS avec certificats des deux côtés). Savoir ce qu'il doit garantir te permet de le choisir, et de le configurer.
