## Pourquoi Kubernetes ?

Docker Compose pilote des conteneurs **sur une machine**. Kubernetes pilote des conteneurs **sur un groupe de machines** (un *cluster*) : il les répartit, les relance s'ils tombent, les remplace pendant une mise à jour, et maintient en permanence l'**état désiré** que tu as décrit.

## L'architecture

```
                     Plan de contrôle (control-plane)
┌────────────────────────────────────────────────────────────────────────┐
│ kube-apiserver           ← kubectl parle uniquement à lui              │
│ etcd                     la base clé-valeur : tout l'état du cluster   │
│ kube-scheduler           choisit le nœud de chaque nouveau pod         │
│ kube-controller-manager  rapproche l'état réel de l'état désiré        │
└─────────────┬─────────────────────┬─────────────────────┬──────────────┘
              │                     │                     │
       ┌──────┴──────┐       ┌──────┴──────┐       ┌──────┴──────┐
       │     nœud    │       │     nœud    │       │     nœud    │
       │ kubelet     │       │ kubelet     │       │ kubelet     │
       │ kube-proxy  │       │ kube-proxy  │       │ kube-proxy  │
       │ containerd  │       │ containerd  │       │ containerd  │
       └─────────────┘       └─────────────┘       └─────────────┘

 kubelet     lance et surveille les pods du nœud
 kube-proxy  règles réseau des Services
 containerd  le moteur de conteneurs
```

Tout passe par l'**API** : on **déclare** ce qu'on veut (un fichier YAML), les contrôleurs font le reste. C'est le modèle **déclaratif**.

## kind

**kind** (*Kubernetes in Docker*) fait tourner chaque nœud dans un conteneur Docker : un vrai cluster multi-nœuds sur ta VM, créé en une minute, jetable. C'est l'outil des développeurs de Kubernetes eux-mêmes, et parfait pour préparer la CKA.

## kubectl en cinq commandes

```bash
kubectl get nodes                 # lister
kubectl describe node <nom>       # tout le détail, et les événements
kubectl get pods -A               # les pods de tous les namespaces
kubectl apply -f fichier.yaml     # déclarer un état
kubectl explain deployment.spec   # la documentation de l'API, dans le terminal
```

> 💡 À l'examen CKA, `kubectl explain` et la documentation officielle sont autorisés : apprends à t'en servir plutôt qu'à tout mémoriser.
