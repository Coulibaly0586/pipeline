## Un processus

Un programme en cours d'exécution. Il a un **PID** (identifiant), un **PPID** (le PID de son parent), un **utilisateur**, un **état** et une ligne de commande.

```bash
ps -ef                              # tous les processus
ps -o pid,ppid,user,stat,etime,cmd -p 1234
pgrep -a python3                    # trouver par nom
top                                 # en direct (q pour quitter) ; htop est plus agréable
```

Le PID **1** est le premier processus du système : **systemd** sur la plupart des distributions. Tous les autres en descendent (`pstree -p`).

## Premier plan, arrière-plan

| | |
|---|---|
| `commande &` | lance en arrière-plan ; `jobs` les liste |
| `Ctrl+Z` puis `bg` | suspend, puis reprend en arrière-plan |
| `fg %1` | ramène la tâche 1 au premier plan |
| `nohup commande &` | ignore le signal **SIGHUP** envoyé à la fermeture du terminal |

## Les signaux

Un **signal** est un message envoyé à un processus (`kill -SIGNAL PID`) :

| Signal | Numéro | Effet attendu | Peut être intercepté ? |
|---|---|---|---|
| `SIGTERM` | 15 | « termine-toi proprement » (défaut de `kill`) | ✅ |
| `SIGINT` | 2 | `Ctrl+C` | ✅ |
| `SIGHUP` | 1 | terminal fermé, ou « recharge ta configuration » | ✅ |
| `SIGKILL` | 9 | arrêt **immédiat** par le noyau | ❌ |

> ⚠️ `kill -9` ne laisse au programme **aucune chance** de terminer son travail : fichiers à moitié écrits, connexions coupées net, verrous jamais libérés. On l'utilise seulement quand `SIGTERM` ne suffit pas. C'est d'ailleurs ce que fait `systemctl stop` : SIGTERM, puis SIGKILL après un délai (90 s par défaut).

Mémo intercepte SIGTERM : il finit les requêtes en cours, écrit « arrêt propre » dans son journal, puis s'arrête. C'est ce qu'on attend de tout service.
