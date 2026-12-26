---
title: La publication
points: 30
checks:
  - name: "nginx publie la nouvelle instance sur equipe.localhost"
    run: |-
      curl -s -H 'Host: equipe.localhost' http://localhost/sante
    expect:
      contains: '"utilisateur": "equipe"'
  - name: "Mémo répond toujours, comme avant, à toute autre adresse"
    run: |-
      curl -s http://localhost/sante
    expect:
      contains: '"utilisateur": "memo"'
  - name: "Les requêtes de la nouvelle instance ont leur propre journal"
    run: |-
      grep -c 'GET /sante' /var/log/nginx/equipe.access.log
    expect:
      gt: 0
  - name: "Le site equipe est activé, à côté de celui de Mémo"
    run: |-
      ls /etc/nginx/sites-enabled/ | sort | paste -sd' '
    expect:
      matches: "(^| )equipe(\\.conf)?( |$)"
hints:
  - "Un second fichier dans /etc/nginx/sites-available, activé par un lien dans sites-enabled (chapitre 9)."
  - "server_name equipe.localhost ; le site de Mémo garde default_server."
  - "nginx -t avant systemctl reload nginx : une erreur de syntaxe couperait aussi Mémo."
---

**Ce qui est attendu :**

- un site nginx pour `equipe.localhost`, qui relaie vers la nouvelle instance ;
- Mémo, inchangé, qui répond toujours à toutes les autres adresses ;
- un journal d'accès séparé : `/var/log/nginx/equipe.access.log` ;
- rien de nouveau dans le pare-feu : seul nginx (port 80) est exposé, la nouvelle instance reste sur la boucle locale.
