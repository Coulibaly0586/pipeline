---
title: Un cluster kind, et l'image de Mémo dedans
points: 25
checks:
  - name: "Les outils sont aux bonnes versions (kind 0.33, kubectl 1.37, Helm 4.3)"
    run: |-
      echo "$(kind version) $(kubectl version --client) $(helm version --short)"
    expect:
      matches: "(?s)kind v0\\.33\\.0.*v1\\.37\\.4.*v4\\.3\\.3"
  - name: "Le cluster gitops est prêt"
    run: |-
      kubectl --context kind-gitops get nodes --no-headers | grep -cw Ready
    expect:
      equals: "1"
  - name: "L'image memo:2.0.0 est chargée dans le cluster"
    run: |-
      docker exec gitops-control-plane crictl images | grep -c "docker.io/library/memo *2.0.0"
    expect:
      equals: "1"
hints:
  - "Les outils s'installent comme au chapitre 1 du cours Kubernetes ; déjà faits si tu l'as suivi."
  - "kind get clusters liste les clusters ; kind delete cluster --name gitops pour repartir de zéro."
---

Si tu as suivi le cours **Kubernetes**, `kind`, `kubectl` et `helm` sont déjà installés. Sinon :

```bash
curl -fsSLo kind https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64
curl -fsSLO "https://dl.k8s.io/release/v1.37.4/bin/linux/amd64/kubectl"
echo "$(curl -fsSL https://dl.k8s.io/release/v1.37.4/bin/linux/amd64/kubectl.sha256)  kubectl" | sha256sum -c -
curl -fsSLO https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz
echo "$(curl -fsSL https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz.sha256sum | awk '{print $1}')  helm-v4.3.3-linux-amd64.tar.gz" | sha256sum -c -
tar -xzf helm-v4.3.3-linux-amd64.tar.gz linux-amd64/helm
sudo install -m 755 kind kubectl linux-amd64/helm /usr/local/bin/
rm -rf kind kubectl helm-v4.3.3-linux-amd64.tar.gz linux-amd64
```

Un cluster d'un seul nœud suffit ici. Le fichier `kind.yaml` publie trois ports : la release installée à la main (chapitres 1 et 2), puis un par environnement géré par Argo CD (chapitres 3 à 5) :

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: gitops
nodes:
  - role: control-plane
    extraPortMappings:
      - containerPort: 30080   # Mémo installé à la main avec Helm
        hostPort: 8090
      - containerPort: 30081   # Mémo en staging
        hostPort: 8091
      - containerPort: 30082   # Mémo en production
        hostPort: 8092
```

Récupère Mémo (la version du cours Observabilité, avec `/metrics`), construis son image et charge-la dans le cluster :

```bash
mkdir -p ~/memo-gitops && cd ~/memo-gitops
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
cp -r /tmp/pipeline/projets/obs-memo app && rm -rf /tmp/pipeline
# … crée kind.yaml, puis :
kind create cluster --config kind.yaml
docker build -t memo:2.0.0 app/
kind load docker-image memo:2.0.0 --name gitops
kubectl get nodes
```
