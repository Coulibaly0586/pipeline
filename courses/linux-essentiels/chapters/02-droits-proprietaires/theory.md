## Utilisateurs et groupes

Chaque fichier appartient à **un utilisateur** et à **un groupe**. Chaque processus tourne sous **un utilisateur**. C'est la base de toute la sécurité Linux.

- `id` : qui suis-je, dans quels groupes ?
- `/etc/passwd` : les comptes ; `/etc/group` : les groupes (lisibles avec `getent`).
- **root** (UID 0) peut tout faire : on ne l'utilise que ponctuellement, via `sudo`.

## Les droits rwx

```
-rw-r----- 1 memo deploiement 4096 notes.json
 │└┬┘└┬┘└┬┘   │    │
 │ │  │  │    │    └ groupe propriétaire
 │ │  │  │    └ utilisateur propriétaire
 │ │  │  └ les autres : ---  (rien)
 │ │  └ le groupe   : r--  (lecture)
 │ └ le propriétaire : rw-  (lecture, écriture)
 └ type : - fichier, d dossier, l lien
```

| | Fichier | Dossier |
|---|---|---|
| **r** (4) | lire le contenu | lister les noms |
| **w** (2) | modifier | créer / supprimer des fichiers dedans |
| **x** (1) | exécuter | **entrer** (traverser) |

En octal, on additionne : `rw-` = 4+2 = **6**, `r-x` = 5, `rwx` = 7. Donc `chmod 640` = `rw-r-----`.

- `chmod 640 f`, `chmod g+w,o-rwx f` : changer les droits ;
- `chown memo:memo f` : changer le propriétaire (root seulement) ;
- `umask` : les droits **retirés** par défaut à la création (souvent `022`).

## Les bits spéciaux

- **setgid** sur un dossier (`chmod 2775`) : les fichiers créés dedans **héritent du groupe du dossier**. Idéal pour un dossier partagé par une équipe.
- **sticky bit** (`chmod 1777`, comme `/tmp`) : chacun ne peut supprimer que ses propres fichiers.
- **setuid** sur un exécutable : il s'exécute avec les droits de son propriétaire (`passwd`). À éviter dans tes propres programmes.

## Le moindre privilège

> ⚠️ Un service ne tourne **jamais** en root. S'il est compromis, l'attaquant hérite de ses droits : avec un utilisateur dédié, sans shell, qui ne peut écrire que dans son dossier de données, les dégâts restent limités.
