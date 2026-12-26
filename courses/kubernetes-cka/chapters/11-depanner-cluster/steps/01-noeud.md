---
title: Un nœud NotReady
points: 40
checks:
  - name: "rapports/noeud.txt montre le nœud qui ne donne plus de nouvelles"
    run: |-
      grep -c "Kubelet stopped posting node status" rapports/noeud.txt
    expect:
      gt: 0
  - name: "Il contient aussi l'état du kubelet, relevé sur le nœud"
    run: |-
      grep -cE "kubelet.service.*(inactive|dead)|Active: inactive" rapports/noeud.txt
    expect:
      gt: 0
  - name: "Les trois nœuds sont de nouveau Ready"
    run: |-
      kubectl get nodes --no-headers | grep -cw Ready
    expect:
      equals: "3"
hints:
  - "Le nœud passe NotReady une quarantaine de secondes après l'arrêt du kubelet : c'est le délai de grâce du contrôleur de nœuds."
  - "systemctl status rend un code de sortie non nul quand le service est arrêté : ajoute || true pour continuer."
---

Simule la panne : le kubelet de memo-worker2 s'arrête (comme après une mise à jour ratée ou un disque plein).

```bash
cd ~/memo-k8s
docker exec memo-worker2 systemctl stop kubelet
kubectl wait --for=condition=Ready=Unknown node/memo-worker2 --timeout=3m
kubectl get nodes                                  # memo-worker2 : NotReady
```

Diagnostique, en gardant la trace : d'abord ce que voit le cluster, puis ce que dit le nœud.

```bash
kubectl describe node memo-worker2 | tee rapports/noeud.txt | grep -A8 Conditions
docker exec memo-worker2 systemctl status kubelet --no-pager | tee -a rapports/noeud.txt || true
docker exec memo-worker2 journalctl -u kubelet --no-pager -n 5
```

Les conditions du nœud passent à `Unknown` (« Kubelet stopped posting node status ») et le service est `inactive (dead)`. Répare :

```bash
docker exec memo-worker2 systemctl start kubelet
kubectl wait --for=condition=Ready node/memo-worker2 --timeout=3m
kubectl get nodes
```

> 💡 Au bout de 5 minutes `NotReady`, Kubernetes aurait évincé les pods du nœud pour les recréer ailleurs : c'est la toleration `node.kubernetes.io/unreachable` (300 s) ajoutée d'office à chaque pod.
