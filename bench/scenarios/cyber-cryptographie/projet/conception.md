# L'échange de dossiers entre Akwaba et Lagune

## Ce que l'on protège

Les dossiers envoyés chaque soir au laboratoire : personne d'autre que Lagune ne doit les lire, et Lagune doit être sûre qu'ils viennent d'Akwaba, sans modification, et qu'ils sont nouveaux.

## Contre qui

Un opérateur ou un pirate qui contrôle la plateforme d'échange : il peut lire, modifier, supprimer, recopier et remettre les colis. Aussi contre Lagune elle-même, qui voudrait présenter un colis signé à un autre laboratoire.

## Comment

Contenu signé : un en-tête JSON (`de`, `pour`, `numero`) précédé de sa longueur, puis le dossier.

- À l'envoi : signer l'ensemble avec la clé Ed25519 d'Akwaba, puis enfermer la signature et le message dans une enveloppe X25519, HKDF et AES-256-GCM, pour la clé publique de Lagune.
- À la réception : ouvrir, vérifier la signature, puis l'expéditeur, le destinataire et le numéro, et seulement alors écrire le fichier. Au moindre doute, rien n'est écrit.

## Ce qui n'est pas couvert

- La suppression d'un colis : elle se voit, car il manque un numéro, mais il faut redemander l'envoi.
- Une machine compromise chez l'un des deux partenaires.
- Le vol de la clé privée de Lagune : tous les colis gardés par l'attaquant s'ouvriraient. Elle est donc renouvelée chaque trimestre.
- L'ordinateur quantique : un dossier médical doit rester secret trente ans, l'échange X25519 devra devenir hybride avec ML-KEM.
