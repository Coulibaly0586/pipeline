## Une clé, deux sens

En chiffrement **symétrique**, la même clé chiffre et déchiffre. C'est rapide, et c'est ce qui protège presque toutes les données du monde : disques, sauvegardes, trafic web une fois la connexion établie.

**AES** chiffre des blocs de 16 octets. Un fichier en contient des milliers : il faut une façon de les enchaîner, un **mode**.

| Mode | Cache les répétitions | Détecte une modification | Verdict |
|---|---|---|---|
| **ECB** | non | non | jamais |
| CBC | oui | non | ancien, à accompagner d'un HMAC |
| CTR | oui | non | brique de base, pas à utiliser seul |
| **GCM** | oui | **oui** | le choix courant |
| ChaCha20-Poly1305 | oui | **oui** | équivalent, rapide sans matériel dédié |

Les deux derniers sont des chiffrements **authentifiés** (AEAD) : ils chiffrent et scellent en une opération. **Utilise-les par défaut.**

## Le nonce

Si l'on chiffrait deux fois le même message avec la même clé, on obtiendrait le même résultat, et l'espion saurait que le message est identique. On ajoute donc un **nonce** : un nombre utilisé **une seule fois** avec une clé donnée.

- il n'est **pas secret** : on le range devant le message chiffré ;
- il ne doit **jamais** resservir avec la même clé. Avec GCM ou CTR, deux messages sous le même nonce se dévoilent l'un l'autre, et avec GCM on peut même ensuite fabriquer de faux messages. Tu exploiteras cette erreur au chapitre 6.

Avec AES-GCM, un nonce aléatoire de 12 octets convient tant qu'on reste sous environ 4 milliards de messages par clé. Au-delà, on change de clé.

## Les données associées

Un AEAD peut aussi authentifier une information **non chiffrée** : le nom du fichier, un numéro de version, l'usage prévu. Déplacer un morceau chiffré d'un contexte à un autre le rend alors invalide.

## Le vrai problème : la clé

Chiffrer ne supprime pas le secret, cela le **déplace** : au lieu de protéger 300 dossiers, on protège 32 octets. C'est un gros progrès, à condition de savoir :

- d'où vient la clé : d'un générateur fait pour (`openssl rand`, `secrets`), jamais d'un mot de passe utilisé tel quel ;
- où elle dort : pas à côté des données, pas dans le dépôt Git ;
- qui peut la lire, et comment on la change.

Et perdre la clé, c'est perdre les données. Un rançongiciel n'est rien d'autre que cela : du bon chiffrement, avec une clé que tu n'as pas.
