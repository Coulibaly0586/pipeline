## La demande

L'équipe produit veut une seconde instance de Mémo, **en production**, à côté de celle que tu as construite pendant le cours. Le responsable de la plateforme a fixé ses règles : sécurité imposée par le namespace, haute disponibilité, mises à jour sans coupure, réseau fermé par défaut.

Tu travailles sur le cluster `memo` du cours, dans `~/memo-k8s`. Range tes manifestes dans `manifests/projet/` : c'est ce que tu montreras.

## Les règles du jeu

- Aucune commande n'est donnée : tout a été vu dans les chapitres 2 à 11.
- Les vérifications regardent le **résultat** dans le cluster, pas la façon d'y arriver.
- Mémo n'a pas besoin de volume ici : chaque réplica garde ses notes en local (une vraie production utiliserait une base partagée).

| Exigence | Chapitre |
|---|---|
| sondes, limites, utilisateur non root | 2 |
| Service, HTTPRoute | 3 |
| ConfigMap | 4 |
| stratégie de mise à jour | 6 |
| NetworkPolicy | 7 |
| répartition, PodDisruptionBudget | 9 |

## Une règle nouvelle : Pod Security Admission

Un label sur le namespace suffit pour que Kubernetes **refuse** tout pod qui ne respecte pas le niveau `restricted` :

```yaml
metadata:
  labels:
    pod-security.kubernetes.io/enforce: restricted
```

`restricted` exige des conteneurs : `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities: drop: ["ALL"]` et `seccompProfile: type: RuntimeDefault`. Le cours **Sécurité de Kubernetes** l'approfondit.

> 💡 Pour un portfolio : pousse `manifests/projet/` dans un dépôt Git, avec un README qui explique chaque choix (pourquoi 3 réplicas, pourquoi `minAvailable: 2`, ce que bloque la NetworkPolicy).
