## Ce qui casserait

Un ordinateur quantique n'est pas un ordinateur plus rapide : il excelle sur quelques problèmes précis. Malheureusement, deux d'entre eux protègent Internet.

| Famille | Exemples | Face à un grand ordinateur quantique |
|---|---|---|
| échange de clés et signatures classiques | RSA, Diffie-Hellman, X25519, ECDSA, Ed25519 | **cassés** (algorithme de Shor, 1994) |
| chiffrement symétrique | AES-256, ChaCha20 | tiennent, avec une marge réduite (algorithme de Grover) |
| hachage | SHA-256, SHA-3, HMAC | tiennent |

Aucune machine publique n'en est capable aujourd'hui, et personne ne connaît la date. Alors, pourquoi s'en occuper maintenant ?

## « Récolter maintenant, déchiffrer plus tard »

Un adversaire patient peut **enregistrer** aujourd'hui des échanges chiffrés, et les ouvrir dans quinze ans. Un code à usage unique n'aura plus aucune valeur. Un dossier médical, si.

Le raisonnement de Michele Mosca tient en une inégalité. Il est déjà trop tard si :

> durée pendant laquelle le secret doit tenir **+** temps nécessaire pour migrer **>** temps avant la machine quantique

Les **signatures** sont moins urgentes : on ne peut pas falsifier rétroactivement une connexion d'hier. Elles le deviennent pour ce qui vit longtemps : un logiciel embarqué, un acte signé pour trente ans.

## Les nouveaux standards

Publiés par le NIST en août 2024, après huit ans de concours public :

| Standard | Rôle | Remplace |
|---|---|---|
| **ML-KEM** (FIPS 203, ex-Kyber) | établir une clé partagée | X25519, ECDH, RSA |
| **ML-DSA** (FIPS 204, ex-Dilithium) | signer | Ed25519, ECDSA, RSA |
| **SLH-DSA** (FIPS 205, ex-SPHINCS+) | signer, avec des hypothèses plus prudentes | en secours |

D'autres suivent : FN-DSA (Falcon), et HQC, choisi en 2025 comme secours de ML-KEM. Fin 2026, ils ne sont pas finalisés : vérifie leur état avant de t'en servir.

Ils fonctionnent sur des ordinateurs **ordinaires**. Leur défaut principal est la taille : une clé publique ML-KEM-768 fait 1 184 octets, contre 32 pour X25519.

## L'hybride

Ces algorithmes sont jeunes. On les **combine** donc avec un ancien : il faudrait casser les **deux** pour lire l'échange. C'est le choix de TLS avec `X25519MLKEM768`, déjà proposé par défaut par les navigateurs récents et par OpenSSL 3.5.

## L'agilité

La vraie leçon : les algorithmes changent, il faut pouvoir en changer. Une organisation **agile** sait où elle utilise de la cryptographie, et n'a pas d'algorithme gravé au milieu du code. Tout commence par un **inventaire**.
