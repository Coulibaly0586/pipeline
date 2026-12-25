---
title: Lancer Mémo en arrière-plan avec nohup
points: 35
checks:
  - name: "logs/memo.pid contient un numéro de processus"
    run: |-
      cat logs/memo.pid
    expect:
      matches: "^[0-9]+$"
  - name: "Le journal de Mémo montre son démarrage, avec ce même PID"
    run: |-
      grep -q "démarré sur 127.0.0.1:8080 (pid $(cat logs/memo.pid)," logs/memo-manuel.log
  - name: "Le processus est bien un enfant de ton shell ou de systemd (PPID relevé)"
    run: |-
      grep -Eq '^ *[0-9]+ +[0-9]+ ' rapports/processus.txt
hints:
  - "$! contient le PID de la dernière commande lancée en arrière-plan."
  - "Le PID du journal et celui du fichier doivent être identiques : relance les trois commandes ensemble si besoin."
---

```bash
cd ~/serveur/app
nohup python3 memo.py > ../logs/memo-manuel.log 2>&1 &
echo $! > ../logs/memo.pid
cd ~/serveur
sleep 1 && cat logs/memo-manuel.log
```

Observe-le sous tous les angles :

```bash
ps -o pid,ppid,user,stat,etime,cmd -p "$(cat logs/memo.pid)" | tee rapports/processus.txt
pgrep -a -f memo.py
curl -s http://127.0.0.1:8080/sante; echo
```

Ferme maintenant ton terminal, rouvre-le : grâce à `nohup`, Mémo tourne toujours (`curl` répond). **Ne l'arrête pas encore**.
