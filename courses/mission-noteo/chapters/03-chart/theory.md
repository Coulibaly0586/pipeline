## Les exigences de l'équipe plateforme

Chez Notéo, tout ce qui tourne sur le cluster respecte une même liste. Elle n'est pas là pour faire joli : chaque ligne vient d'un incident passé.

| Exigence | Ce qu'elle évite |
|---|---|
| sonde de **disponibilité** (*readiness*) sur `/sante` | envoyer du trafic à un conteneur qui démarre encore |
| sonde de **vie** (*liveness*) sur `/sante` | garder un conteneur bloqué qui ne répond plus |
| **requêtes** CPU et mémoire, **limite** mémoire | un pod qui affame ses voisins, ou qui est tué au hasard |
| `runAsNonRoot`, `allowPrivilegeEscalation: false` | un conteneur compromis qui devient root sur le nœud |
| image **à version fixe** (`memo:2.0.0`), `imagePullPolicy: IfNotPresent` | savoir exactement ce qui tourne |
| les données sur un **volume persistant** (PVC) | perdre toutes les notes au premier redémarrage du pod |
| un Service **NodePort 30095** | l'adresse que la supervision et les tests connaissent |

## Le stockage, le point délicat

Mémo range ses notes dans **un fichier** (`/app/data/notes.json`). Deux conséquences, notées dans l'état des lieux :

- **un seul réplica** : deux Mémo qui écrivent le même fichier se marcheraient dessus ;
- le volume doit être **inscriptible par l'UID 10001**, l'utilisateur de l'image. Le réglage `fsGroup: 10001` du pod donne ce droit au groupe, sur tout le volume monté.

Le volume est demandé par une **PersistentVolumeClaim** (`ReadWriteOnce`, 1 Go). kind fournit un stockage local au nœud (`standard`) : parfait pour un seul réplica.

## Valider à la main, une fois

Avant de confier le déploiement à Git, on installe le chart **une fois** à la main (`helm install`), comme on le ferait en recette : on corrige plus vite un chart qu'on voit échouer. Au jalon suivant, Argo CD prendra le relais, et cette installation manuelle disparaîtra.
