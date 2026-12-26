## Le problème

Après avoir modifié la configuration de nginx, il faut le recharger. Une tâche « recharger nginx » à la fin du playbook le ferait **à chaque lancement**, même quand rien n'a changé : des coupures inutiles, et un playbook qui n'est plus idempotent.

## Les handlers

Un **handler** est une tâche qui ne s'exécute que si une autre tâche le **notifie**, et seulement si cette tâche a réellement changé quelque chose (`changed`) :

```yaml
  tasks:
    - name: Configurer le site
      ansible.builtin.template:
        src: site.conf.j2
        dest: /etc/nginx/sites-available/memo
      notify: Recharger nginx        # seulement si le fichier change

  handlers:
    - name: Recharger nginx
      ansible.builtin.service:
        name: nginx
        state: reloaded
```

- Les handlers tournent **à la fin du play**, une seule fois, même si dix tâches les ont notifiés.
- Si une tâche échoue avant, les handlers notifiés ne tournent pas (option `--force-handlers` pour les forcer).
- `listen:` permet à plusieurs handlers de répondre à un même nom : ici, vérifier la configuration **puis** recharger. Ils s'exécutent dans l'ordre où ils sont écrits.

## Recharger ou redémarrer

| `state:` | Effet |
|---|---|
| `reloaded` | relit la configuration sans couper les connexions (nginx le permet) |
| `restarted` | arrête puis relance : une courte coupure |

> ⚠️ Une configuration nginx invalide fait échouer le rechargement. On la teste d'abord avec `nginx -t`. C'est le rôle du handler de vérification.
