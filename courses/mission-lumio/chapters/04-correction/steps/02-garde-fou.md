---
title: Le garde-fou
points: 50
checks:
  - name: "Le contrôle de santé de Mémo vérifie que ses données sont sur un volume"
    run: |-
      docker inspect -f '{{json .Config.Healthcheck.Test}}' "$(docker compose ps -q memo)" | grep -cE 'ismount|mountpoint|/proc/mounts'
    expect:
      equals: "1"
  - name: "Mémo est déclaré en bonne santé (healthy)"
    run: |-
      docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q memo)"
    expect:
      equals: "healthy"
  - name: "Le garde-fou a été vu échouer : un Mémo sans volume est unhealthy (livrables/essai-garde-fou.txt)"
    run: |-
      tail -n 1 livrables/essai-garde-fou.txt
    expect:
      equals: "unhealthy"
hints:
  - "healthcheck: test: dans compose.yaml remplace celui de l'image : il doit toujours vérifier /sante, en plus du volume."
  - "Pour l'essai, docker run accepte le même contrôle avec --health-cmd : une seule chaîne, passée à sh."
  - "Le statut passe de starting à unhealthy après plusieurs échecs : attends interval × retries."
---

Ajoute dans `compose.yaml` un **contrôle de santé** à Mémo qui échoue si :

- `/sante` ne répond pas (le contrôle actuel de l'image) ;
- **ou** si le dossier des données (`MEMO_DATA_DIR`) n'est pas un point de montage.

Redéploie avec `--wait` : la commande ne rend la main qu'une fois Mémo `healthy`, et échoue sinon.

```bash
cd ~/lumio
docker compose up -d --wait
docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q memo)"
```

Puis **vois-le échouer** : lance un Mémo 2.2.0 jetable, avec le même contrôle de santé mais **sans volume**, attends son verdict, et garde-en la trace. La dernière ligne doit être son état final :

```bash
cd ~/lumio
docker run -d --name memo-essai \
  --health-cmd "<ton contrôle de santé>" --health-interval 2s --health-retries 3 \
  lumio-memo:2.2.0
sleep 15
docker inspect -f '{{.State.Health.Status}}' memo-essai | tee livrables/essai-garde-fou.txt
docker rm -f memo-essai
```

Note le résultat dans la main courante : c'est une action du post-mortem déjà faite.
