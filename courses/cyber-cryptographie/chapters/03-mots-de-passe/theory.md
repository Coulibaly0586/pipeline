## Pourquoi ne pas les chiffrer ?

Un mot de passe chiffré se déchiffre : celui qui vole la base vole souvent la clé avec. Or le site n'a jamais besoin de **lire** un mot de passe, seulement de **vérifier** celui qu'on lui présente. Une fonction à sens unique suffit donc.

## Pourquoi SHA-256 ne suffit pas ?

Parce qu'il est **rapide**. C'est une qualité pour un fichier de 4 Go, et un défaut ici. Un seul cœur d'ordinateur essaie plus d'un million de MD5 par seconde en Python ; une carte graphique, des milliards. Et les humains choisissent des mots de passe prévisibles : un mot, une année, un point d'exclamation.

## Le sel

Sans **sel**, deux personnes ayant le même mot de passe ont la même empreinte, et une table calculée une fois sert contre tout le monde. Un sel est une valeur aléatoire, **différente pour chaque compte**, mélangée au mot de passe :

- il n'est pas secret : il est rangé avec l'empreinte ;
- il oblige l'attaquant à recommencer tout le travail pour **chaque** compte.

Il ne rend pas chaque essai plus lent. Pour cela, il faut un coût.

## Le coût

| Fonction | Son idée | Usage |
|---|---|---|
| **Argon2id** | lente, et gourmande en **mémoire**, ce qui gêne les cartes graphiques | le premier choix |
| scrypt | même idée, plus ancienne | si Argon2 n'est pas disponible |
| bcrypt | lente, peu de mémoire ; au-delà de 72 octets, le mot de passe est ignoré ou refusé selon les bibliothèques | systèmes existants |
| PBKDF2 | répète un HMAC des centaines de milliers de fois | quand une norme l'impose |

Le minimum donné par l'OWASP pour Argon2id est de 19 Mio de mémoire, 2 passages et 1 fil. C'est un **minimum** : on monte jusqu'à ce qu'une connexion prenne une fraction de seconde sur ses propres serveurs. Ces réglages sont écrits dans l'empreinte, on peut donc les durcir plus tard, à la prochaine connexion de chacun.

## Choisir un mot de passe

Les recommandations récentes, dont celles du NIST, vont contre de vieilles habitudes :

- la **longueur** compte plus que les symboles : une phrase de quelques mots au hasard vaut mieux que `P@ssw0rd!` ;
- on **refuse** les mots de passe déjà vus dans des fuites ;
- on **n'impose pas** de changement régulier sans raison : il produit `Printemps2027!` après `Hiver2026!` ;
- un **gestionnaire** de mots de passe en crée un différent par site. La réutilisation est ce que les attaquants exploitent le plus ;
- et on ajoute un **second facteur** : le meilleur mot de passe se fait voler par hameçonnage.
