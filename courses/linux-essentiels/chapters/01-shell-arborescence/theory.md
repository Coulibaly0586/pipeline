## Le projet du cours : le serveur de Mémo

Tout au long du cours, tu administres **un vrai serveur** qui héberge **Mémo**, une petite API de notes écrite en Python. Au dernier chapitre, ce serveur aura : un utilisateur dédié, des droits stricts, un service systemd durci, nginx en façade, SSH par clé, un pare-feu et des sauvegardes automatiques. Exactement ce qu'on attend d'un DevOps.

## Le shell

Le **shell** (ici `bash`) lit tes commandes et les exécute. Une commande suit toujours la même forme :

```bash
commande -options arguments
ls -l /etc          # « liste, en format long, le contenu de /etc »
```

`man ls` affiche le manuel d'une commande ; `ls --help` un résumé. **Tab** complète les noms, **↑** rappelle les commandes précédentes, `Ctrl+R` cherche dans l'historique.

## L'arborescence (FHS)

Sous Linux, **tout part de la racine `/`**. Il n'y a pas de `C:` : un disque supplémentaire est « monté » dans un dossier.

| Dossier | Contenu |
|---|---|
| `/etc` | la **configuration** du système et des services |
| `/var` | les données qui **varient** : journaux (`/var/log`), caches, bases |
| `/home` | les dossiers personnels des utilisateurs (`~` = le tien) |
| `/srv` | les données des **services** hébergés (Mémo y vivra) |
| `/usr` | les programmes installés (`/usr/bin`, `/usr/lib`) |
| `/tmp` | les fichiers temporaires (vidés au redémarrage) |
| `/proc`, `/sys` | des fichiers « virtuels » qui exposent l'état du noyau |

## Chemins absolus et relatifs

- **Absolu** : part de la racine, valable partout : `/etc/hostname`.
- **Relatif** : part du dossier courant (`pwd`) : `app/memo.py`, `../logs`.
- `.` = le dossier courant, `..` = le dossier parent, `~` = ton dossier personnel.

> 💡 Dans un script ou un fichier de configuration, utilise **des chemins absolus** : le dossier courant d'un service n'est pas le tien.
