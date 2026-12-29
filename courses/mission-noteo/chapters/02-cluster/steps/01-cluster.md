---
title: Le cluster noteo
points: 50
checks:
  - name: "Le cluster noteo a deux nœuds prêts"
    run: |-
      kubectl --context kind-noteo get nodes --no-headers | grep -c " Ready "
    expect:
      equals: "2"
  - name: "Dont un nœud de travail, hors du plan de contrôle"
    run: |-
      kubectl --context kind-noteo get nodes -l '!node-role.kubernetes.io/control-plane' --no-headers | wc -l
    expect:
      equals: "1"
  - name: "Le port 8095 de la machine mène au NodePort 30095"
    run: |-
      docker port noteo-control-plane 30095/tcp
    expect:
      contains: ":8095"
hints:
  - "La configuration de kind : un fichier avec deux entrées dans nodes, et des extraPortMappings sur le nœud de contrôle."
  - "kind create cluster --name noteo --config … : le nom donne le contexte kubectl kind-noteo."
  - "Les outils : les mêmes commandes d'installation que dans le cours GitOps (chapitre 1)."
---

Installe les outils (s'ils ne sont pas déjà là, dans ces versions) :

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

Puis crée le cluster **noteo**, aux exigences de l'équipe plateforme (la théorie) : deux nœuds, et le port 8095 de la machine vers le NodePort 30095. La configuration de kind est à écrire toi-même, dans `~/noteo/kind.yaml`.

Quand c'est fait :

```bash
kubectl --context kind-noteo wait --for=condition=Ready nodes --all --timeout=3m   # le nœud de travail arrive après le plan de contrôle
kubectl --context kind-noteo get nodes -o wide
docker port noteo-control-plane
```
