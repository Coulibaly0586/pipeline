## Pourquoi signer ?

Sans signature, **rien ne garantit qu'une image n'a pas été altérée** : registre compromis, attaque réseau, mauvais push. Une signature vérifie :

- l'**intégrité** : le contenu est intact ;
- l'**authenticité** : il vient bien de l'éditeur attendu.

C'est une brique de base de la sécurité de la chaîne d'approvisionnement logicielle (*supply chain*).

## Docker Content Trust (DCT) : pour l'examen

- Basé sur **Notary v1** (The Update Framework).
- Activé par une variable : **`export DOCKER_CONTENT_TRUST=1`**. `docker push` signe, et `docker pull` **refuse les images non signées**.
- Commandes : `docker trust key generate`, `docker trust signer add`, `docker trust sign`, `docker trust inspect`.
- Deux niveaux de clés : la **root key** (maîtresse, gardée hors ligne) et la **repository key**.

> ⚠️ DCT et Notary v1 sont **en fin de vie**, et ne fonctionnent pas avec un registre Distribution seul (il faut un serveur Notary). L'écosystème est passé à **Cosign**. Mais DCT reste au programme du DCA.

## Cosign (Sigstore) : ce qu'on utilise pour Nourri

- **Une paire de clés** :
  - **`cosign.key`** (privée, protégée par mot de passe) **signe**. Elle reste chez toi ou dans la CI.
  - **`cosign.pub`** (publique) **vérifie**. Elle est distribuée aux serveurs de production.
- La signature est stockée **dans le registre lui-même**, à côté de l'image (un tag `sha256-<digest>`).
- On signe un **digest** (immuable), jamais un tag (mobile).

```
  Poste admin / CI                 Registre                   Serveur de prod
  cosign.key ──sign──► image@sha256 + signature ◄──verify── cosign.pub
```

Par défaut, Cosign publie aussi chaque signature dans un **journal public de transparence** (Rekor). Pour un registre privé de formation, on le désactive : c'est le rôle de `--tlog-upload=false` à la signature et de `--insecure-ignore-tlog=true` à la vérification.
