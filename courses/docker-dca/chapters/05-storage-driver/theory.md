Le **storage driver** gère **comment les layers d'une image sont empilés** et comment fonctionne la couche en écriture du conteneur (copy-on-write, chapitre 11). Il ne concerne **pas les volumes**, qui le contournent (chapitre 28).

## Quel driver selon le système ?

| Système | Driver recommandé |
|---|---|
| Debian / Ubuntu | **overlay2** |
| RHEL / Rocky / Alma | **overlay2** (devicemapper : ancien, déprécié, retiré des versions récentes) |
| Disque en btrfs ou zfs | `btrfs`, `zfs` |
| Docker récent (v29+) | nouvelles installations : **containerd image store** (snapshotter `overlayfs`) |

Pour l'examen DCA : **overlay2 est le driver par défaut et recommandé** sur les distributions Linux modernes.

> ⚠️ **Changer de driver rend invisibles les images et conteneurs existants** : ils restent sur le disque dans l'ancien format. Il faut tout retélécharger ou reconstruire. On le choisit une fois, au début.

## overlay2 en une image

```
  Conteneur :   [ upperdir   ]  ← couche en écriture (propre au conteneur)
                ──────────────
  Image     :   [ lowerdir 3 ]  ← layers en lecture seule
                [ lowerdir 2 ]
                [ lowerdir 1 ]
                ──────────────
  Vue finale :  [  merged    ]  ← ce que voit le processus : la fusion des couches
```

Les données sont dans `/var/lib/docker/overlay2/` : un dossier par layer, chacun ne contenant que **la différence** avec le précédent. Avec le containerd image store, elles sont sous `/var/lib/containerd/`.
