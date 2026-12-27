---
title: Le troisième serveur
points: 35
checks:
  - name: "web3 fait partie du groupe web de l'inventaire"
    run: |-
      ansible-inventory --graph web | grep -cE '\|--web[123]$'
    expect:
      equals: "3"
  - name: "Mémo répond sur web3, derrière nginx (port 8083)"
    run: |-
      curl -s http://127.0.0.1:8083/sante
    expect:
      contains: '"statut": "ok"'
  - name: "web3 signe ses réponses, comme les autres"
    run: |-
      curl -sI http://127.0.0.1:8083/ | grep -i "^x-servi-par:" | tr -d '\r'
    expect:
      matches: "(?i)^x-servi-par: web3$"
  - name: "Mémo y tourne comme service systemd, avec son jeton déchiffré dans un fichier réservé à root"
    run: |-
      echo "$(docker exec web3 systemctl is-enabled memo) $(docker exec web3 systemctl is-active memo) $(docker exec web3 stat -c '%a %U' /etc/memo/memo.env)"
    expect:
      equals: "enabled active 600 root"
hints:
  - "Une ligne dans l'inventaire suffit : web3 et son port SSH."
  - "Si web3 doit avoir sa propre couleur, c'est un fichier dans host_vars/ (chapitre 3)."
  - "Le playbook avance un serveur à la fois : web1 et web2 ne changeront rien, web3 recevra tout."
---

**Ce qui est attendu :**

- `web3` dans le groupe `web` de l'inventaire ;
- le playbook appliqué : web3 sert la page et l'API Mémo derrière nginx, sur le port **8083** ;
- web3 configuré **exactement** comme les deux autres : en-tête `X-Servi-Par`, service systemd, jeton déchiffré par Vault dans `/etc/memo/memo.env` (600, root).
