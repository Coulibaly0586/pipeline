---
title: Le service
points: 40
checks:
  - name: "L'utilisateur equipe est un compte système, sans shell"
    run: |-
      awk -F: '$1 == "equipe" { print ($3 < 1000 ? "système" : "ordinaire"), $7 }' /etc/passwd
    expect:
      matches: "^système (/usr/sbin/nologin|/sbin/nologin|/bin/false)$"
  - name: "/srv/equipe/data lui appartient, et à lui seul (700)"
    run: |-
      stat -c '%U %a' /srv/equipe/data
    expect:
      equals: "equipe 700"
  - name: "Le service memo-equipe est actif et démarre au boot"
    run: |-
      echo "$(systemctl is-active memo-equipe) $(systemctl is-enabled memo-equipe)"
    expect:
      equals: "active enabled"
  - name: "Il répond sur le port 8081, sous l'utilisateur equipe"
    run: |-
      curl -s http://127.0.0.1:8081/sante
    expect:
      contains: '"utilisateur": "equipe"'
  - name: "Il est durci : système en lecture seule sauf ses données, sans élévation de privilèges"
    run: |-
      systemctl show memo-equipe -p NoNewPrivileges -p ProtectSystem -p ReadWritePaths | sort | paste -sd' '
    expect:
      matches: "^NoNewPrivileges=yes ProtectSystem=strict ReadWritePaths=.*/srv/equipe/data"
  - name: "Il n'écoute que sur la boucle locale"
    run: |-
      ss -ltnH 'sport = :8081' | awk '{print $4}' | sort -u | paste -sd' '
    expect:
      equals: "127.0.0.1:8081"
hints:
  - "useradd --system, avec --shell /usr/sbin/nologin et --home-dir (chapitre 2)."
  - "Le service de Mémo (chapitre 5) est le modèle : change User, Group, Environment et ReadWritePaths."
  - "Mémo écoute sur 127.0.0.1 par défaut (MEMO_HOST) : ne change rien de ce côté."
---

**Ce qui est attendu :**

- un utilisateur système `equipe`, sans shell de connexion ;
- un dossier `/srv/equipe/data` qui n'est accessible qu'à lui ;
- un service systemd `memo-equipe`, lancé au démarrage, relancé en cas de plantage, qui fait tourner `/srv/memo/app/memo.py` sous l'utilisateur `equipe`, sur le port **8081**, avec ses données dans `/srv/equipe/data` ;
- le même durcissement que Mémo : système de fichiers en lecture seule sauf ses données, aucune élévation de privilèges ;
- une écoute sur la boucle locale uniquement.
