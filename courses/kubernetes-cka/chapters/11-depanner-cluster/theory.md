## Quand ce n'est plus l'application

Au chapitre 8, le cluster allait bien et l'application était cassée. Ici, c'est l'inverse : les manifestes sont bons, mais une pièce du cluster manque.

| Symptôme | Pièce suspecte | Où regarder |
|---|---|---|
| un nœud `NotReady` | le **kubelet** de ce nœud (ou le container runtime, le réseau) | `kubectl describe node`, puis sur le nœud `systemctl status kubelet` et `journalctl -u kubelet` |
| des pods `Pending` **sans aucun événement** | le **kube-scheduler** | `kubectl -n kube-system get pods`, logs du scheduler |
| des Deployments qui ne créent plus de pods | le **kube-controller-manager** | idem |
| `kubectl` ne répond plus du tout | le **serveur d'API** ou **etcd** | sur le nœud : `crictl ps -a`, `crictl logs` |

## Les deux familles de composants

- Le **kubelet** est un service **systemd** sur chaque nœud : on le soigne avec `systemctl` et `journalctl`, comme au cours Linux.
- Les composants du plan de contrôle (serveur d'API, scheduler, controller-manager, etcd) sont des **pods statiques** : décrits par `/etc/kubernetes/manifests/*.yaml`, relancés par le kubelet dès que le fichier change. Une faute de frappe dans ce fichier, et le composant ne démarre plus.

> 💡 Un pod `Pending` sans événement « FailedScheduling » est un signe très net : personne n'a même essayé de le placer. Le scheduler est absent.

Avec kind, chaque nœud est un conteneur : `docker exec memo-worker2 …` revient à se connecter en SSH au nœud.
