## On ne casse pas AES, on passe à côté

| Erreur | Conséquence | À la place |
|---|---|---|
| **clé dans le code** | tous ceux qui lisent le dépôt l'ont, pour toujours (l'historique Git la garde) | un coffre, un fichier hors dépôt |
| **nonce réutilisé** | les messages se dévoilent l'un l'autre | aléatoire neuf, ou compteur fiable |
| **hasard prévisible** (`random`) | l'attaquant calcule le prochain jeton | `secrets`, `openssl rand` |
| **chiffrer sans authentifier** | falsification invisible | un AEAD |
| **MD5, SHA-1** | collisions | SHA-256 ou mieux |
| **comparer avec `==`** | fuite par le temps de réponse | `hmac.compare_digest` |
| **oublier un contrôle** (date, destinataire, nom) | un vieux message valide ressert | tout vérifier, refuser par défaut |
| **message d'erreur bavard** | l'attaquant apprend pourquoi il a échoué | une seule réponse : refusé |

## Le hasard

Un ordinateur sait mal improviser. Il y a deux familles de générateurs :

- les générateurs **statistiques** (`random` en Python, `Math.random()` en JavaScript) : rapides, parfaits pour une simulation, et **entièrement prévisibles** après avoir observé assez de sorties ;
- les générateurs **cryptographiques** (`secrets`, `/dev/urandom`, `openssl rand`) : imprévisibles même pour qui a vu tout ce qui précède.

Clé, nonce, sel, jeton, lien de réinitialisation : toujours la seconde famille.

Un cas réel : en 2010, la signature des logiciels de la PlayStation 3 a été cassée parce que Sony utilisait toujours le **même** nombre « aléatoire » dans ECDSA. Deux signatures suffisaient pour calculer la clé privée. Ed25519, conçu après, calcule ce nombre à partir du message : l'erreur devient impossible.

## Une méthode de relecture

Face à un code qui touche à la cryptographie, pose ces questions dans l'ordre :

1. d'où vient la **clé**, qui la lit, comment la change-t-on ?
2. d'où vient le **hasard** ?
3. l'algorithme est-il **actuel**, et la bibliothèque reconnue ?
4. tout ce qui est reçu est-il **authentifié avant** d'être utilisé ?
5. que vérifie-t-on **en plus** de la signature : date, destinataire, usage, rejeu ?
6. que se passe-t-il quand ça **échoue** ?
