## La demande

L'équipe pédagogique veut son propre carnet de notes, séparé de celui de Mémo : une **seconde instance** de la même application, sur le même serveur. Mêmes exigences que pour Mémo, mais tu les appliques seul.

| | Mémo (le cours) | La nouvelle instance |
|---|---|---|
| utilisateur | `memo` | `equipe` |
| données | `/srv/memo/data` | `/srv/equipe/data` |
| port local | 8080 | **8081** |
| service | `memo` | `memo-equipe` |
| adresse publique | `http://localhost` | `http://equipe.localhost` |
| sauvegardes | `/srv/memo/sauvegardes` | `/srv/equipe/sauvegardes` |

Le code ne change pas : les deux instances lancent le même `/srv/memo/app/memo.py`, réglé par ses variables d'environnement (`MEMO_PORT`, `MEMO_DATA_DIR`). Le script `/usr/local/bin/memo-sauvegarde` du chapitre 10 se règle aussi par variables (`MEMO_DATA_DIR`, `MEMO_BACKUP_DIR`) : réutilise-le, ne le copie pas.

## Les règles du jeu

- Aucune commande n'est donnée : tout a été vu dans les chapitres 2 à 10.
- Les vérifications regardent le **résultat** sur le serveur, pas la façon d'y arriver.
- Mémo doit continuer à fonctionner exactement comme avant.

| Exigence | Chapitre |
|---|---|
| utilisateur système, droits | 2 |
| service systemd durci | 5 |
| écoute locale, pare-feu | 8 |
| site nginx, journal | 9 |
| timer de sauvegarde | 10 |

> 💡 Pour un portfolio : garde tes fichiers (unités systemd, site nginx) dans un dépôt Git, avec un README qui explique le durcissement choisi et la façon de restaurer une sauvegarde.
