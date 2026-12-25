## RBAC

Par défaut, un pod reçoit un **compte de service** (ServiceAccount) qui peut parler à l'API. RBAC (*Role-Based Access Control*) décide qui peut faire quoi :

| Objet | Rôle |
|---|---|
| **Role** | des droits dans **un namespace** : verbes (`get`, `list`, `delete`…) sur des ressources |
| **ClusterRole** | la même chose, pour tout le cluster |
| **RoleBinding** | attribue un Role à un utilisateur, un groupe ou un ServiceAccount |

```bash
kubectl auth can-i delete pods -n memo --as=system:serviceaccount:memo:lecteur   # no
```

> ⚠️ Le moindre privilège, encore : un outil de supervision n'a besoin que de `get` et `list`, jamais de `delete` ni de lire les Secrets.

## NetworkPolicy

Par défaut, **tous les pods peuvent joindre tous les pods**, tous namespaces confondus. Une **NetworkPolicy** filtre le trafic par étiquettes et namespaces :

```yaml
podSelector: {matchLabels: {app: memo}}   # à qui s'applique la règle
policyTypes: [Ingress]                    # on filtre le trafic entrant
ingress:
  - from:
      - namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: traefik}}
```

Dès qu'une NetworkPolicy sélectionne un pod, **tout ce qui n'est pas autorisé est refusé**. Le filtrage est fait par le plugin réseau (CNI) : celui de kind (kindnet) applique les NetworkPolicies ; Calico et Cilium aussi.

Ici : seul Traefik (namespace `traefik`) peut joindre Mémo. Un pod compromis ailleurs dans le cluster ne peut plus l'atteindre.
