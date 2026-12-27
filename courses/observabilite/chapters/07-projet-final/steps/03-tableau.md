---
title: Le tableau de bord
points: 30
checks:
  - name: "Le tableau de bord sondes est chargé depuis un fichier"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/dashboards/uid/sondes | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['meta'].get('provisioned'), d['dashboard'].get('uid'))"
    expect:
      equals: "True sondes"
  - name: "Il montre l'état des sondes et leur durée"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/dashboards/uid/sondes | grep -o '"expr":"[^"]*"' | grep -c -e "probe_success" -e "probe_duration_seconds"
    expect:
      gt: 1
  - name: "Le fichier du tableau de bord est dans grafana/dashboards/"
    run: |-
      grep -l '"uid": *"sondes"' grafana/dashboards/*.json | wc -l
    expect:
      equals: "1"
hints:
  - "Le plus simple : construis le tableau dans Grafana, exporte-le en JSON, range le fichier dans grafana/dashboards/ avec \"uid\": \"sondes\" (chapitre 3)."
  - "Un panneau « stat » pour probe_success (1 vert, 0 rouge), une courbe pour probe_duration_seconds."
---

**Ce qui est attendu :**

- un tableau de bord **`sondes`** (uid), **chargé depuis un fichier** de `grafana/dashboards/` ;
- un panneau sur l'**état** des sondes (`probe_success`) et un sur leur **durée** (`probe_duration_seconds`).

✔️ **Projet terminé.** Tu sais maintenant ce que voit l'utilisateur, pas seulement ce que dit l'application, avec un outil que tu as appris seul, une alerte testée et un tableau de bord en code. Prochaine étape : le [cours Kubernetes](/cours/kubernetes-cka).
