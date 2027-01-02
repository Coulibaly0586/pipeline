## Protéger quoi, contre qui ?

La **cybersécurité** protège des informations et les systèmes qui les traitent, contre des accidents et surtout contre des **adversaires** : des gens qui réfléchissent, s'adaptent et cherchent l'endroit que tu as oublié. C'est ce qui la distingue de la fiabilité : une panne ne fait pas exprès.

Trois idées à garder tout au long du parcours :

- **La sécurité absolue n'existe pas.** On réduit le risque à un niveau acceptable, pour un coût acceptable.
- **Le défenseur doit tenir partout, l'attaquant n'a besoin que d'une entrée.** D'où plusieurs couches de protection, et de quoi détecter celui qui est passé.
- **La technique ne suffit pas.** Beaucoup d'attaques commencent par un courriel, un mot de passe réutilisé ou une mise à jour repoussée.

## Dix attaques, dix leçons

| Année | Ce qui s'est passé | La leçon |
|---|---|---|
| **1988** | Le **ver Morris** se propage seul et paralyse une partie de l'Internet naissant. Les États-Unis créent ensuite le premier CERT, une équipe de réponse aux incidents. | il faut des équipes prêtes à réagir |
| **2000** | **ILOVEYOU**, une fausse lettre d'amour en pièce jointe, touche des millions d'ordinateurs. | on attaque aussi les gens, pas que les machines |
| **2010** | **Stuxnet** sabote des centrifugeuses nucléaires en Iran. | un programme peut casser du matériel, et un État peut être l'attaquant |
| **2013** | **Target**, une chaîne de magasins américaine, est attaquée en passant par un prestataire de climatisation. | tes fournisseurs font partie de ta surface d'attaque |
| **2016** | Des pirates volent 81 millions de dollars à la **banque centrale du Bangladesh**, par de faux ordres de virement SWIFT. | un métier (ici le virement) a besoin de ses propres contrôles |
| **2017** | **WannaCry** chiffre des centaines de milliers de machines, dont des hôpitaux britanniques. Le correctif existait depuis deux mois. | mettre à jour à temps |
| **2017** | **NotPetya**, caché dans la mise à jour d'un logiciel comptable ukrainien, détruit les données d'entreprises du monde entier. | des sauvegardes hors d'atteinte sauvent une entreprise |
| **2020** | **SolarWinds** : une porte dérobée est glissée dans la mise à jour officielle d'un outil d'administration. | la chaîne d'approvisionnement se surveille |
| **2021** | **Colonial Pipeline** : un compte VPN ancien, sans second facteur, suffit à faire arrêter un oléoduc. Fin 2021, **Log4Shell** touche une bibliothèque Java présente partout. | l'authentification forte, et l'inventaire de ses logiciels |
| **2024** | **XZ** : une porte dérobée, introduite patiemment dans un outil libre, est découverte par un ingénieur intrigué par une demi-seconde de lenteur. | la curiosité est une compétence de sécurité |

Relis la colonne de droite : ces dix leçons forment presque tout le programme du parcours.

## Attaquer pour apprendre, oui, mais chez soi

Comprendre une attaque demande de la reproduire. On ne le fait **que** dans un labo isolé, ou avec une autorisation écrite : ailleurs, c'est un délit, même « pour voir », même sans rien casser. Le chapitre 6 y revient en détail.

Ici, tout se passe dans un conteneur, joignable seulement depuis ta machine : la **Clinique Akwaba**, une clinique fictive d'Abidjan. Son site de rendez-vous est volontairement mal configuré. Ses patients, ses courriels et ses adresses sont inventés.

## Lire un journal

Chaque demande reçue par un site laisse une ligne :

```text
192.0.2.10 - - [14/Sep/2026:07:02:00 +0000] "POST /connexion HTTP/1.1" 401 30 "-" "Mozilla/5.0 …"
```

| Morceau | Sens |
|---|---|
| `192.0.2.10` | l'adresse de celui qui demande |
| `14/Sep/2026:07:02:00` | la date et l'heure |
| `POST /connexion` | l'action et la page |
| `401` | la réponse : 200 accepté, 401 identifiants refusés, 404 page inconnue |
| `30` | la taille de la réponse, en octets |
| `Mozilla/5.0 …` | le programme utilisé (il peut mentir) |

Une ligne seule ne dit presque rien. C'est **l'ensemble** qui raconte une histoire : combien, à quelle vitesse, dans quel ordre.
