---
title: Router, puis faire sonner
points: 40
checks:
  - name: "La configuration d'Alertmanager est valide"
    run: |-
      docker compose exec -T alertmanager amtool check-config /etc/alertmanager/alertmanager.yml | grep -c SUCCESS
    expect:
      equals: "1"
  - name: "MemoLent (avertissement) est arrivé sur le canal tickets"
    run: |-
      python3 -c "import json; n=[json.loads(l) for l in open('bipeur/notifications.jsonl')]; print(any(x['canal'] == 'tickets' and x['alerte'] == 'MemoLent' and x['statut'] == 'firing' for x in n))"
    expect:
      equals: "True"
  - name: "MemoErreurs (critique) est arrivé sur le canal astreinte, jamais sur tickets"
    run: |-
      python3 -c "import json; n=[json.loads(l) for l in open('bipeur/notifications.jsonl') if 'MemoErreurs' in l]; print({x['canal'] for x in n})"
    expect:
      equals: "{'astreinte'}"
  - name: "La résolution de MemoErreurs a été notifiée"
    run: |-
      python3 -c "import json; n=[json.loads(l) for l in open('bipeur/notifications.jsonl')]; print(any(x['alerte'] == 'MemoErreurs' and x['statut'] == 'resolved' for x in n))"
    expect:
      equals: "True"
hints:
  - "Les routes sont lues dans l'ordre ; ce qui ne correspond à aucune part vers le receiver de la route racine."
  - "Sans trafic, pas de taux d'erreur : charge.sh doit tourner pendant le mode chaos."
  - "send_resolved: true, sinon la fin de l'alerte n'est jamais notifiée."
---

Le routage, `alertmanager/alertmanager.yml` : par défaut un ticket ; ce qui est **critique** part à l'astreinte.

```yaml
route:
  receiver: tickets               # par défaut : un ticket, traité aux heures de bureau
  group_by: [alertname]
  group_wait: 10s                 # attendre un peu, pour regrouper les alertes qui arrivent ensemble
  group_interval: 30s
  repeat_interval: 4h             # rappeler une alerte toujours active toutes les 4 heures
  routes:
    - matchers: ['severity="critique"']
      receiver: astreinte         # le critique réveille quelqu'un

receivers:
  - name: astreinte
    webhook_configs:
      - url: http://bipeur:9000/astreinte
        send_resolved: true
  - name: tickets
    webhook_configs:
      - url: http://bipeur:9000/tickets
        send_resolved: true
```

```bash
cd ~/memo-sre
docker compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
docker compose restart alertmanager
```

Un petit script de trafic, `charge.sh` :

```bash
cat > charge.sh <<'EOF'
#!/usr/bin/env bash
# Du trafic pour Mémo : des lectures, en boucle, pendant N secondes (60 par défaut)
fin=$(( SECONDS + ${1:-60} ))
while (( SECONDS < fin )); do
  curl -s -o /dev/null http://127.0.0.1:8080/notes &
  sleep 0.2
done
wait
EOF
chmod +x charge.sh
```

D'abord, Mémo **lent** (800 ms par requête) : un avertissement, qui doit finir en ticket.

```bash
curl -s -X POST -d '{"latence_ms": 800}' http://127.0.0.1:8080/chaos
./charge.sh 150        # MemoLent attend 1 minute (for: 1m) avant de sonner
```

Puis Mémo **en erreur** : c'est critique, l'astreinte sonne.

```bash
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos
./charge.sh 75
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos        # retour à la normale
./charge.sh 75                                              # du trafic sain : l'alerte se résout
docker compose logs --tail 6 bipeur
cat bipeur/notifications.jsonl
```

Dans Alertmanager (http://localhost:9093), les alertes actives et leur receiver. Dans le fichier du bipeur : `firing` à l'arrivée, `resolved` à la fin.
