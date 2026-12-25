## Le Service

Les pods naissent et meurent, avec une nouvelle adresse à chaque fois. Un **Service** donne une adresse **stable** et répartit le trafic entre les pods qui portent ses étiquettes.

| Type | Joignable depuis |
|---|---|
| `ClusterIP` (défaut) | l'intérieur du cluster : `http://memo.memo.svc.cluster.local` |
| `NodePort` | un port de chaque nœud (30000 à 32767) |
| `LoadBalancer` | une adresse externe fournie par le cloud |

Le DNS interne résout `memo` (même namespace) ou `memo.memo.svc.cluster.local`.

## D'Ingress à la Gateway API

Pendant des années, on publiait les applications HTTP avec un objet **Ingress** et le contrôleur **ingress-nginx**. Ce contrôleur a été **mis à la retraite par le projet Kubernetes en mars 2026** : plus de correctifs, même de sécurité. La voie recommandée est la **Gateway API**, plus expressive et portable :

| Objet | Qui le gère | Rôle |
|---|---|---|
| **GatewayClass** | l'éditeur de l'implémentation | « quelle technologie » (Traefik, Envoy, Cilium…) |
| **Gateway** | l'équipe plateforme | un point d'entrée : ports, protocoles, certificats |
| **HTTPRoute** | l'équipe applicative | « tel nom d'hôte, tel chemin → tel Service » |

Les rôles sont séparés : une équipe ajoute ses routes sans toucher au point d'entrée commun.

## Helm

**Helm** installe une application complète (des dizaines d'objets) à partir d'un **chart** versionné et paramétrable. Ici, le chart officiel de Traefik, avec ses valeurs dans un fichier `values.yaml` versionné.

> 💡 Ce cluster n'a pas de répartiteur de charge cloud : Traefik est publié en **NodePort 30080**, relié au port **8088** de la VM par la configuration kind du chapitre 1.
