---
title: Construire l'image et la charger dans le cluster
points: 25
checks:
  - name: "L'image memo:1.0.0 est présente sur les nœuds du cluster"
    run: |-
      docker exec memo-worker crictl images | grep -cE 'docker.io/library/memo +1\.0\.0'
    expect:
      equals: "1"
hints:
  - "kind load copie une image locale dans chaque nœud : sans registre, c'est le moyen le plus simple."
  - "imagePullPolicy: IfNotPresent est indispensable : avec Always, Kubernetes chercherait l'image sur Docker Hub."
---

On reprend Mémo et son Dockerfile (cours CI/CD) :

```bash
cd ~/memo-k8s
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/cicd-memo
cp -r /tmp/pipeline/projets/cicd-memo app && rm -rf /tmp/pipeline
docker build -t memo:1.0.0 app
kind load docker-image memo:1.0.0 --name memo
docker exec memo-worker crictl images | grep memo
```
