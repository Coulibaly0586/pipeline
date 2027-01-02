## Les trois propriétés

| Propriété | La question | Chez Akwaba | Quand on la perd |
|---|---|---|---|
| **Confidentialité** | qui peut lire ? | le motif de consultation d'un patient | une fuite |
| **Intégrité** | est-ce exact, et qui a pu le modifier ? | la dose sur une ordonnance | une erreur de traitement |
| **Disponibilité** | est-ce là quand on en a besoin ? | l'agenda du jour, à 8 h | une salle d'attente bloquée |

En anglais, on dit la **triade CIA** (*confidentiality, integrity, availability*). Devant n'importe quel incident ou projet, pose les trois questions : elles évitent d'oublier la moitié du problème. Un rançongiciel, par exemple, attaque la disponibilité (fichiers chiffrés) **et** la confidentialité (fichiers volés avant, avec menace de publication).

Les trois n'ont pas le même poids partout. Pour un site d'information, la confidentialité compte peu. Dans un hôpital, l'intégrité d'une dose peut passer avant tout. C'est **le métier** qui décide, pas l'informaticien seul.

On ajoute souvent deux notions :

- l'**authenticité** : est-ce bien cette personne qui a écrit cela ?
- la **traçabilité** : peut-on savoir qui a fait quoi ? Sans les journaux du chapitre 1, l'intrusion serait restée invisible.

## Les moyens de protection

| Moyen | Protège surtout | Limite |
|---|---|---|
| contrôle d'accès | la confidentialité | un compte volé passe quand même |
| chiffrement | la confidentialité | la clé devient le secret à protéger |
| empreinte (*hash*), signature | l'intégrité | une empreinte détecte, elle ne répare pas |
| sauvegarde | la disponibilité, l'intégrité | non testée, elle n'existe peut-être pas |
| redondance | la disponibilité | copie aussi les erreurs et les fichiers chiffrés |

Une **empreinte** résume un fichier en une suite fixe de caractères. Changer une lettre la change entièrement, et on ne sait pas fabriquer un autre fichier qui ait la même (avec SHA-256). Elle ne cache rien : ce n'est pas un chiffrement.

## La règle 3-2-1

**3** copies des données, sur **2** supports différents, dont **1** hors du site. Depuis les rançongiciels, on ajoute : une copie **hors ligne ou impossible à modifier**, et des **restaurations testées**. Deux chiffres se décident avec le métier :

- le **RPO** : combien de données accepte-t-on de perdre ? (une sauvegarde par nuit : jusqu'à un jour) ;
- le **RTO** : en combien de temps faut-il être reparti ?

## Le moindre privilège et la défense en profondeur

- **Moindre privilège** : chacun n'a que les accès nécessaires à son travail, et pour le temps nécessaire.
- **Défense en profondeur** : plusieurs barrières différentes. Si l'une cède, la suivante ralentit l'attaquant et laisse une trace.
