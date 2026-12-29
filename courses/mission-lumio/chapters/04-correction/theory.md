## La cause racine

Le retour arrière a soigné le symptôme ; la 2.2.0 n'est toujours pas déployable. Pour trouver la cause, on remonte la chaîne avec des **« pourquoi ? »** successifs :

- les clients ne voyaient plus leurs notes. *Pourquoi ?* Mémo 2.2.0 lisait un fichier vide ;
- *pourquoi ?* il lisait `/var/lib/memo`, et le volume est monté sur `/app/data` ;
- *pourquoi ?* l'image a changé son dossier de données, et la configuration de production ne fixait pas ce dossier : elle dépendait d'un réglage **interne à l'image** ;
- *pourquoi personne ne l'a vu ?* rien ne vérifiait, au déploiement, que Mémo lisait bien ses données sur le volume.

Les deux dernières réponses sont les vraies causes : elles ne concernent pas une personne, mais **le système**.

## Deux corrections, pas une

1. **La correction** : la production fixe elle-même ce qui la concerne. Le chemin des données et le point de montage du volume sont décidés **au même endroit**, dans le `compose.yaml` : soit on fixe `MEMO_DATA_DIR` sur le volume, soit on monte le volume là où la nouvelle version écrit.
2. **Le garde-fou** : un contrôle de santé (`healthcheck`) qui échoue si le dossier des données **n'est pas un point de montage**. Un Mémo qui écrirait dans son conteneur est alors déclaré `unhealthy`, et `docker compose up --wait` échoue **au déploiement**, au lieu de laisser les clients le découvrir.

```python
# Vrai seulement si le dossier est un point de montage (un volume)
import os
os.path.ismount(os.environ["MEMO_DATA_DIR"])
```

Un garde-fou ne vaut que s'il a été **vu échouer** : on l'essaie sur une configuration fautive avant de lui faire confiance.
