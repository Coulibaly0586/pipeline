---
title: Déclencher une vraie alerte, puis sa résolution
points: 50
checks:
  - name: "L'e-mail d'alerte MemoTropDErreurs est arrivé"
    run: |-
      curl -s "http://127.0.0.1:8025/api/v1/messages?limit=200" | python3 -c "import json,sys; print(sum('FIRING' in m['Subject'] and 'MemoTropDErreurs' in m['Subject'] for m in json.load(sys.stdin)['messages']))"
    expect:
      gt: 0
  - name: "Puis l'e-mail de résolution"
    run: |-
      curl -s "http://127.0.0.1:8025/api/v1/messages?limit=200" | python3 -c "import json,sys; print(sum('RESOLVED' in m['Subject'] and 'MemoTropDErreurs' in m['Subject'] for m in json.load(sys.stdin)['messages']))"
    expect:
      gt: 0
  - name: "Mémo est revenu à la normale (mode chaos désactivé)"
    run: |-
      curl -s http://127.0.0.1:8080/chaos
    expect:
      equals: "{\"taux_erreur\": 0.0, \"latence_ms\": 0}"
hints:
  - "L'alerte demande plus de 5 % d'erreurs ET du trafic : garde ./charge.sh en marche."
  - "pending puis firing : il faut que la condition reste vraie pendant toute la durée de for (1 minute)."
---

Provoque une panne partielle : 30 % d'erreurs, avec du trafic.

```bash
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos
./charge.sh 3000 &
```

Observe la progression, en 2 à 3 minutes :

1. le panneau « Erreurs » de Grafana passe au-dessus de 5 % ;
2. l'onglet **Alerts** de Prometheus : `MemoTropDErreurs` passe **pending**, puis **firing** après 1 minute ;
3. Alertmanager la reçoit ; Mailpit affiche l'e-mail **[FIRING:1] MemoTropDErreurs**.

Répare, et attends la résolution (le ratio sur 5 minutes doit redescendre sous 5 %, quelques minutes) :

```bash
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
# Mailpit reçoit ensuite **[RESOLVED] MemoTropDErreurs**
wait                                   # attend la fin de charge.sh
```

> 💡 Regarde le corps de l'e-mail : la `description` donne la valeur et la requête LogQL à lancer. Une alerte doit dire au lecteur quoi faire en premier.
