---
title: Une page d'accueil, et la preuve de l'idempotence
points: 40
checks:
  - name: "La page d'accueil annonce Mémo sur les deux serveurs"
    run: |-
      for p in 8081 8082; do curl -s "http://127.0.0.1:$p/" | grep -c "Mémo"; done | sort -u
    expect:
      matches: "^[1-9][0-9]*$"
  - name: "Relancé, le playbook ne change plus rien (changed=0 sur tous les serveurs)"
    run: |-
      out=$(ansible-playbook site.yml --check 2> /dev/null); t=$(grep -cE '^\S+\s+: ok=' <<< "$out"); p=$(grep -cE '^\S+\s+: ok=.*changed=0 .*failed=0' <<< "$out"); echo "$p/$t"
    expect:
      matches: "^([2-9])/\\1$"
hints:
  - "copy avec content: écrit le texte donné, et seulement s'il diffère de ce qui est déjà là."
  - "mode: rend les droits explicites ; ansible-lint le demandera au chapitre 7."
---

Ajoute une tâche à la fin de `site.yml` (au même niveau que les deux autres) :

```yaml
    - name: Page d'accueil provisoire
      ansible.builtin.copy:
        content: "Mémo arrive bientôt\n"
        dest: /var/www/html/index.html
        owner: root
        group: root
        mode: "0644"
```

Prévisualise d'abord, puis applique :

```bash
ansible-playbook site.yml --check --diff     # ce qui changerait, sans rien toucher
ansible-playbook site.yml
curl -s http://127.0.0.1:8081/
```

Relance une deuxième fois : c'est le test de l'idempotence.

```bash
ansible-playbook site.yml                    # changed=0 partout
```

> 💡 Compare avec `ansible web -b -m command -a "apt-get install -y nginx"` : relancée, la commande s'exécute à chaque fois et apparaît toujours `changed`. Un module dédié vérifie d'abord l'état, puis n'agit que si nécessaire.
