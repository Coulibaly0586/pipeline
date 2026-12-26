---
title: Un déploiement serveur par serveur, vérifié
points: 45
checks:
  - name: "Le play avance un serveur à la fois et s'arrête à la première erreur"
    run: |-
      grep -cE "^  (serial: 1|max_fail_percentage: 0)$" site.yml
    expect:
      equals: "2"
  - name: "Chaque serveur est vérifié avant de passer au suivant"
    run: |-
      grep -c "ansible.builtin.uri" site.yml
    expect:
      gt: 0
  - name: "Les rôles ont chacun leur tag"
    run: |-
      ansible-playbook site.yml --list-tags 2> /dev/null | grep "TASK TAGS"
    expect:
      matches: "memo.*nginx|nginx.*memo"
  - name: "Le playbook complet reste idempotent, et propre pour ansible-lint"
    run: |-
      out=$(ansible-playbook site.yml --check 2> /dev/null); t=$(grep -cE '^\S+\s+: ok=' <<< "$out"); p=$(grep -cE '^\S+\s+: ok=.*changed=0 .*failed=0' <<< "$out"); echo "$p/$t" && ansible-lint --offline -q > /dev/null 2>&1 && echo lint-ok
    expect:
      matches: "^([2-9])/\\1\\s+lint-ok$"
hints:
  - "serial et max_fail_percentage se placent au niveau du play, comme hosts."
  - "post_tasks s'exécutent après les rôles, à la fin du play de chaque serveur."
---

Le `site.yml` final :

```yaml
- name: Serveurs web de Mémo
  hosts: web
  become: true
  serial: 1
  max_fail_percentage: 0
  roles:
    - role: memo
      tags: memo
    - role: nginx
      tags: nginx
  post_tasks:
    - name: Mémo répond sur ce serveur, derrière nginx
      ansible.builtin.uri:
        url: http://127.0.0.1/sante
        return_content: true
      register: sante
      until: sante.status == 200 and sante.json.statut == "ok"
      retries: 10
      delay: 2
      tags: always
```

Observe le déroulement : tout le play sur `web1`, sa vérification de santé, puis `web2`.

```bash
ansible-playbook site.yml
ansible-playbook site.yml --list-tags
ansible-playbook site.yml --tags memo      # seulement le rôle memo (et la vérification : tags: always)
ansible-lint
```

Mémo est déployé, configuré et vérifié sur deux serveurs par du code versionné, relu par un linter, et mis à jour sans coupure. C'est le quotidien d'une équipe d'exploitation. Reste le **projet final** : un troisième serveur, et des serveurs durcis.
