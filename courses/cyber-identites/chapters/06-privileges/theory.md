## Les clés du royaume

Un compte d'administrateur peut tout lire, tout changer, et effacer les traces. C'est ce que cherche un attaquant après être entré. La gestion de ces accès s'appelle **PAM** (*Privileged Access Management*).

Les règles de base :

- **Deux comptes** pour un administrateur : un pour le courriel et le web, un autre pour administrer. Un courriel piégé n'ouvre alors que le premier.
- **Pas de droit permanent** : on demande l'élévation, pour une raison et une durée. Le reste du temps, le compte volé ne vaut rien. C'est le **juste-à-temps** (*just-in-time*).
- **Un passage obligé** : le **bastion**, seule machine d'où l'on administre les autres. On y concentre la surveillance.
- **Une trace**, envoyée ailleurs que sur la machine administrée.
- **Un compte de secours** (*break glass*) : pour le jour où le fournisseur d'identité est en panne. Mot de passe long, dans une enveloppe scellée, alerte à chaque usage, et **essai régulier**.

## Le problème des clés SSH

`authorized_keys` est commode : on ajoute une clé, et elle marche pour toujours. Cinq ans plus tard, personne ne sait à qui sont les quarante clés du serveur, ni lesquelles sont celles de gens partis.

Un **certificat SSH** règle la question. Une autorité signe ta clé publique, en y inscrivant :

| Champ | Exemple | Rôle |
|---|---|---|
| identité | `mariam` | apparaît dans le journal du serveur |
| principal | `exploitation` | sous quel compte on peut entrer |
| validité | 30 minutes | après, plus rien à retirer |
| numéro | `1798907320` | relie la connexion à la demande |

Le serveur ne connaît que la **clé publique de l'autorité**. Nouvelle arrivée, départ : aucun serveur à modifier. La contrepartie : la clé de l'autorité ouvre tout. En production, elle vit dans un coffre (Vault sait signer des clés SSH) ou un module matériel, jamais sur un poste.

## Les pièges de sudo

`sudo` donne **une commande** avec les droits de root. Encore faut-il que cette commande ne permette pas d'en lancer d'autres.

| Ligne | Le piège |
|---|---|
| `/usr/bin/find` | `find … -exec` lance n'importe quoi |
| `/usr/bin/vim`, `less`, `awk`, `python3` | ouvrent un shell |
| `/bin/cat /var/log/app/*` | `*` accepte aussi `../../../etc/shadow` |
| `/opt/scripts/sauve.sh` | si l'utilisateur peut modifier le script |
| `ALL, !/bin/bash` | il suffit de copier bash sous un autre nom |

Le site **GTFOBins** recense les programmes qui permettent de sortir de leur cadre. Les attaquants le consultent ; fais-le avant eux.

La bonne ligne : un chemin complet, des arguments **exacts**, aucun joker. Et `""` quand la commande n'accepte aucun argument.
