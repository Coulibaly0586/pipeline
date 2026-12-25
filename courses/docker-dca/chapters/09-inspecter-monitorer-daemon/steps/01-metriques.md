---
title: Activer les métriques Prometheus du daemon
points: 30
checks:
  - name: "daemon.json déclare metrics-addr"
    run: |-
      python3 -c "import json; print(json.load(open('/etc/docker/daemon.json')).get('metrics-addr', ''))"
    expect:
      equals: "127.0.0.1:9323"
  - name: "Les métriques répondent sur 127.0.0.1:9323"
    run: |-
      curl -s http://127.0.0.1:9323/metrics
    expect:
      exit_code: 0
      contains: "engine_daemon_engine_info"
hints:
  - "metrics-addr demande un restart du daemon (pas un simple reload)."
  - "Pas besoin de \"experimental\": true depuis Docker 20.10."
---

Ajoute la clé à ton `daemon.json` (sans toucher aux autres) :

```json
"metrics-addr": "127.0.0.1:9323"
```

```bash
sudo dockerd --validate --config-file=/etc/docker/daemon.json
sudo systemctl restart docker
curl -s http://127.0.0.1:9323/metrics | grep -E "^engine_daemon_(container_states|engine_info)"
```

Ces métriques seront collectées par Prometheus plus tard dans le parcours. Pour l'instant, repère `engine_daemon_container_states_containers` : le nombre de conteneurs par état.
