#!/usr/bin/env bash
# Contre-test : un fichier dont le contenu change à chaque lancement rend le playbook non idempotent.
# (Une tâche command ne se verrait pas : en mode --check, Ansible ne l'exécute pas.)
source "$(dirname "$0")/lib.sh"
cp site.yml /tmp/site.yml.avant
append_task site.yml <<'YAML'
    - name: Heure du dernier déploiement
      ansible.builtin.copy:
        content: "{{ ansible_date_time.iso8601_micro }}"
        dest: /var/www/html/deploiement.txt
        mode: "0644"
YAML
ansible-playbook site.yml > /dev/null
