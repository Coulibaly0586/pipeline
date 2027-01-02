## Le problème du premier contact

Avec une clé partagée, comment la transmettre la première fois ? Par courriel, l'espion la lit aussi. Et pour que 50 personnes se parlent deux à deux, il faudrait 1 225 clés.

La cryptographie **asymétrique** donne à chacun une **paire** :

- une clé **privée**, qui ne quitte jamais son propriétaire ;
- une clé **publique**, qu'on distribue à tout le monde.

| Je veux… | J'utilise | Le destinataire utilise |
|---|---|---|
| **chiffrer** pour Lagune | la clé **publique de Lagune** | sa clé privée |
| **signer** en tant qu'Akwaba | la clé **privée d'Akwaba** | la clé publique d'Akwaba |

C'est le point le plus souvent confondu. Une astuce : demande-toi **qui doit être le seul** à pouvoir faire l'opération. Lire le courrier de Lagune : Lagune seule, donc sa clé privée. Signer comme Akwaba : Akwaba seule, donc sa clé privée.

## L'échange de clés

**Diffie-Hellman** permet à deux personnes de calculer le **même secret**, chacune avec sa clé privée et la clé publique de l'autre, sans jamais l'envoyer. Sa version moderne la plus courante est **X25519**.

Le secret obtenu n'est pas directement une clé : on le passe dans une fonction de **dérivation** (HKDF), qui produit une clé propre et la lie à son contexte.

## Le chiffrement hybride

L'asymétrique est lent, et limité à de petits messages. On combine :

1. un échange de clés produit une clé AES, neuve ;
2. AES-GCM chiffre le contenu, quelle que soit sa taille.

TLS, Signal, PGP, `age` : tous font cela. Dans une application, préfère une brique toute faite, comme le standard **HPKE** ou l'outil **age**, à ton propre assemblage. Ici, tu l'assembles pour comprendre ce qu'il y a dedans.

## Les signatures

Une signature prouve qu'un message vient du détenteur de la clé privée, et qu'il n'a pas changé. Tout le monde peut la vérifier, lui seul peut la produire.

| Algorithme | À savoir |
|---|---|
| **Ed25519** | moderne, rapide, signatures de 64 octets, peu de façons de se tromper |
| ECDSA (P-256) | très répandu, notamment dans les certificats |
| RSA | partout pour l'existant ; 2048 bits au minimum, 3072 pour du neuf |

Elle ne dit pas **quand** le message a été signé, ni s'il t'était **destiné**, ni s'il a **déjà servi**. Il faudra l'écrire dans le message : ce sera une partie du projet final.
