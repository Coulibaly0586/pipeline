---
title: L'image de Mémo dans le cluster
points: 50
checks:
  - name: "L'image memo:2.0.0 est présente sur le nœud de travail"
    run: |-
      docker exec noteo-worker crictl images | grep -cE 'docker.io/library/memo +2\.0\.0'
    expect:
      equals: "1"
  - name: "Elle tourne avec un utilisateur non root (UID 10001)"
    run: |-
      docker image inspect memo:2.0.0 -f '{{.Config.User}}'
    expect:
      equals: "memo"
hints:
  - "docker build -t memo:2.0.0 ancien/app, puis kind load docker-image … --name noteo"
  - "kind load charge l'image sur tous les nœuds du cluster, le nœud de travail compris."
---

Construis l'image de Mémo depuis le code de l'existant, avec l'étiquette de la version de production, et charge-la dans le cluster `noteo`.

Vérifie qu'elle est bien arrivée sur le nœud de travail, là où Mémo tournera :

```bash
docker exec noteo-worker crictl images | grep memo
```

L'image tourne avec l'utilisateur `memo` (UID 10001) : retiens ce chiffre, il servira pour le stockage au jalon suivant.
