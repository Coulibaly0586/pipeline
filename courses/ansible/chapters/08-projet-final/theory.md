## La demande

Mémo a du succès : il faut un **troisième serveur**. C'est le vrai test d'une automatisation : un serveur neuf doit être prêt en lançant le playbook, sans aucune commande à la main. Et l'audit de sécurité a une remarque : SSH accepte encore les mots de passe et la connexion de root. Tu ajoutes donc un **rôle de durcissement**, appliqué aux trois serveurs.

Le nouveau serveur, `web3`, se crée comme les deux premiers (chapitre 1), avec ses ports à lui :

```bash
cd ~/memo-ansible
docker run -d --name web3 --hostname web3 --privileged --cgroupns=private \
  --tmpfs /run --tmpfs /run/lock -p 2203:22 -p 8083:80 memo-serveur
```

## Les règles du jeu

- Aucune commande n'est donnée pour la suite : tout a été vu dans les chapitres 1 à 7.
- Les vérifications regardent le **résultat** sur les trois serveurs, et la qualité du projet.
- Rien ne se fait sur les serveurs à la main : tout passe par l'inventaire, les rôles et `site.yml`.

| Exigence | Chapitre |
|---|---|
| inventaire, variables | 1, 3 |
| templates, handlers | 3, 4 |
| rôle | 5 |
| Vault (le jeton de Mémo sur web3) | 6 |
| idempotence, ansible-lint, tags | 2, 7 |

> ⚠️ Un fichier de configuration de SSH invalide, et le serveur n'accepte plus aucune connexion : même plus celle d'Ansible pour réparer. Valide le fichier **avant** de le mettre en place (`validate:`), et garde un terminal ouvert sur un serveur pendant tes essais.

> 💡 Pour un portfolio : montre la sortie de `ansible-playbook site.yml` sur le serveur neuf (tout en `changed`), puis le second passage (tout en `ok`). C'est la meilleure démonstration de ce que vaut ton code.
