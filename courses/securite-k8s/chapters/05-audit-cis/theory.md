## Le benchmark CIS

Le **Center for Internet Security** publie des recommandations de durcissement pour Kubernetes : options du serveur d'API, droits sur les fichiers de configuration, kubelet, etcd, politiques. Elles sont numérotées (par exemple `1.2.1`, `4.2.6`) et servent de référence aux audits de sécurité et aux certifications (CKS).

**kube-bench** les vérifie automatiquement, en lisant la configuration réelle des nœuds.

| Résultat | Sens |
|---|---|
| `PASS` | la recommandation est respectée |
| `FAIL` | elle ne l'est pas, et c'est vérifiable automatiquement |
| `WARN` | à vérifier à la main (kube-bench ne peut pas trancher seul) |
| `INFO` | pour information |

## Lire un rapport avec du recul

Un rapport CIS n'est pas une note à faire monter à 100 %. Chaque `FAIL` se traite :

1. **corriger** si le risque est réel dans ton contexte ;
2. ou **documenter** pourquoi il ne s'applique pas. Par exemple, un cluster kind de laboratoire n'a pas de chiffrement au repos ni de journaux d'audit configurés : normal pour un lab, inacceptable en production.

Sur un service managé (EKS, GKE, AKS), le plan de contrôle est géré par le fournisseur : on n'audite que ce qu'on maîtrise (nœuds, politiques), avec la variante du benchmark propre à ce fournisseur.

> 💡 La sécurité d'un cluster se mesure régulièrement : un audit CIS planifié (un CronJob kube-bench), les rapports de Kyverno, et le scan des images déployées.
