## Quatre garanties

| Besoin | Question | Outil |
|---|---|---|
| **Confidentialité** | qui peut lire ? | chiffrement |
| **Intégrité** | a-t-on modifié le message ? | empreinte avec clé (HMAC), signature, chiffrement authentifié |
| **Authenticité** | qui l'a écrit ? | HMAC entre deux partenaires, signature pour tout le monde |
| **Non-répudiation** | l'auteur peut-il nier ? | signature |

La première erreur est de croire que l'une entraîne les autres. Un fichier chiffré peut avoir été modifié ; un fichier signé reste lisible par tous.

## Une courte histoire

- **Jules César** décale les lettres de l'alphabet. 25 essais suffisent pour tout lire.
- **1883** : Auguste **Kerckhoffs** pose la règle d'or : un système doit rester sûr même si l'adversaire en connaît tous les détails, **sauf la clé**. Un algorithme « secret » n'est pas une protection.
- **Années 1940** : Enigma, la machine allemande, est cassée à Bletchley Park, après les travaux de mathématiciens polonais. Les erreurs d'utilisation y ont beaucoup aidé.
- **1976-1977** : Diffie et Hellman publient l'échange de clés, puis Rivest, Shamir et Adleman le RSA. Deux inconnus peuvent désormais se parler en secret.
- **2001** : AES, choisi après un concours public ouvert au monde entier, devient le standard.
- **2017** : deux fichiers différents ayant la même empreinte **SHA-1** sont publiés. On savait depuis des années qu'il fallait l'abandonner.
- **2024** : le NIST publie les premiers standards **post-quantiques**.

## La règle du cours

> **N'invente pas ta cryptographie.** Utilise des algorithmes publics et étudiés, par des bibliothèques reconnues, avec leurs réglages recommandés.

Les algorithmes modernes ne se cassent presque jamais. Ce qui casse, c'est la façon de s'en servir : une clé dans le code, un nombre réutilisé, une vérification oubliée. Tout le cours porte là-dessus.

## Le hachage

Une fonction de hachage transforme n'importe quel contenu en une **empreinte** de taille fixe. Une bonne fonction est :

- **à sens unique** : on ne retrouve pas le contenu à partir de l'empreinte ;
- **sans collision trouvable** : on ne sait pas fabriquer deux contenus de même empreinte ;
- **sensible** : changer un bit change environ la moitié de l'empreinte.

| Fonction | À utiliser ? |
|---|---|
| MD5, SHA-1 | non : on sait fabriquer des collisions |
| **SHA-256**, SHA-512, SHA-3, BLAKE2 | oui |
| n'importe laquelle, seule, pour un **mot de passe** | non : trop rapide (chapitre 3) |

## Le sceau : HMAC

Une empreinte seule ne prouve rien face à un attaquant : s'il change le fichier, il recalcule l'empreinte. Un **HMAC** mélange une **clé secrète** au calcul. Sans la clé, impossible de produire le bon sceau.

On n'écrit pas soi-même `sha256(clé + message)` : avec SHA-256, cette construction permet de **prolonger** le message sans connaître la clé. HMAC a été conçu pour l'éviter.
