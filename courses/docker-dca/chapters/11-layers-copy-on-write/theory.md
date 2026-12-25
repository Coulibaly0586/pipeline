## Qu'est-ce qu'un layer ?

- Chaque instruction **`RUN`, `COPY`, `ADD`** crée un **nouveau layer** (une couche de fichiers).
- Les autres (`ENV`, `CMD`, `EXPOSE`…) ne modifient que les **métadonnées** (layer de 0 B).
- Les layers sont **empilés** et **partagés** : 10 images basées sur `node:22` ne stockent `node:22` qu'**une fois**.
- Chaque layer est identifié par un **hash sha256** de son contenu, et stocké dans `/var/lib/docker/overlay2/`.

```
 nourri-nextjs:naive
 ┌───────────────────────────────┐
 │ RUN npm run build   (.next)   │  ← layer 4
 │ RUN npm install (node_modules)│  ← layer 3
 │ COPY . .        (sources)     │  ← layer 2
 ├───────────────────────────────┤
 │ node:22  (Debian + Node)      │  ← layers de l'image de base (partagés)
 └───────────────────────────────┘
```

## Copy-on-write (CoW)

- Les layers de l'image sont en **lecture seule**.
- Au démarrage, Docker ajoute **une couche fine en écriture**, propre à chaque conteneur.
- Si le conteneur **modifie** un fichier de l'image, le fichier est d'abord **copié** dans cette couche, puis modifié. L'image **n'est jamais touchée**.
- Supprimer le conteneur = supprimer sa couche en écriture : **les modifications sont perdues** (d'où les volumes, chapitre 28).

## La conséquence à retenir

**Supprimer un fichier dans un layer suivant ne réduit pas la taille** : il est seulement masqué, il existe toujours dans le layer précédent.

```dockerfile
RUN apt-get install -y gros-outil     # +300 Mo
RUN apt-get remove -y gros-outil      # l'image fait TOUJOURS +300 Mo !
```

→ Il faut faire les deux dans **le même `RUN`**… ou utiliser le **multi-stage** (chapitre 13).
