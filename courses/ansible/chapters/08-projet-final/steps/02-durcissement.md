---
title: Le rôle de durcissement
points: 35
checks:
  - name: "Le rôle durcissement a ses tâches, son handler et son template"
    run: |-
      for f in roles/durcissement/tasks/main.yml roles/durcissement/handlers/main.yml; do test -s "$f" && echo "$f"; done | wc -l; ls roles/durcissement/templates/ | grep -c '\.j2$'
    expect:
      matches: "^2\\n[1-9][0-9]*$"
  - name: "Le fichier de SSH est validé par sshd avant d'être mis en place"
    run: |-
      grep -A8 -E "ansible\.builtin\.(template|copy):" roles/durcissement/tasks/main.yml | grep -cE "validate: .*sshd -t"
    expect:
      gt: 0
  - name: "Sur les trois serveurs, SSH refuse mots de passe et root, et n'accepte que l'utilisateur ansible"
    run: |-
      for n in web1 web2 web3; do docker exec "$n" sshd -T 2> /dev/null | grep -E '^(passwordauthentication|permitrootlogin|allowusers) ' | sort | paste -sd' '; done | sort -u
    expect:
      equals: "allowusers ansible passwordauthentication no permitrootlogin no"
  - name: "Ansible se connecte toujours aux trois serveurs"
    run: |-
      ansible web -m ansible.builtin.ping -o 2> /dev/null | grep -c 'SUCCESS'
    expect:
      equals: "3"
hints:
  - "Un fichier dans /etc/ssh/sshd_config.d/ suffit : Ubuntu l'inclut depuis sshd_config."
  - "validate: /usr/sbin/sshd -t -f %s teste le fichier avant de remplacer l'ancien."
  - "Le handler redémarre (ou recharge) le service ssh, seulement si le fichier a changé (chapitre 4)."
---

**Ce qui est attendu :**

- un rôle **`durcissement`** : tâches, handler, template ;
- un fichier de configuration de SSH qui **refuse les mots de passe** et la **connexion de root**, et n'accepte que l'utilisateur **`ansible`** ;
- ce fichier **validé par `sshd -t`** avant d'être mis en place ;
- le service SSH rechargé par un handler, seulement quand le fichier change ;
- Ansible qui se connecte toujours aux trois serveurs.
