## GitOps en quatre principes

| Principe | Concrètement |
|---|---|
| **Déclaratif** | l'état voulu est décrit (manifestes, charts), pas une suite de commandes |
| **Versionné** | cet état vit dans Git : historique, relecture, retour arrière |
| **Tiré** | un agent **dans** le cluster va chercher l'état dans Git ; la CI n'a plus d'accès au cluster |
| **Réconcilié** | l'agent compare sans cesse Git et le cluster, et corrige l'écart |

```
dev ──commit──► Git ◄──lit── Argo CD (dans le cluster) ──applique──► Kubernetes
                                    └─ compare en continu, corrige la dérive
```

Le modèle « tiré » est aussi plus sûr : plus besoin de confier des identifiants du cluster à la CI. Elle se contente de modifier Git.

## Argo CD

- Une **Application** relie une **source** (dépôt Git, chemin, révision, valeurs Helm) à une **destination** (cluster, namespace).
- Son état de **synchronisation** : `Synced` (le cluster correspond à Git) ou `OutOfSync`.
- Son état de **santé** : `Healthy`, `Progressing`, `Degraded`… (les pods démarrent-ils ?).
- Sans politique automatique, Argo CD **signale** l'écart, et on synchronise à la main (bouton *Sync*, ou CLI).

Argo CD rend lui-même le chart (comme `helm template`) puis applique le résultat : il n'y a pas de release Helm dans le cluster, `helm list` ne la montre pas.

## L'accès au dépôt

Argo CD lit le dépôt avec une **clé SSH en lecture** (une *deploy key* sur GitHub), déclarée dans un Secret de son namespace. Dans ce cours, le dépôt vit sur un petit serveur Git en SSH, dans un conteneur relié au réseau de kind : les commandes sont exactement celles de GitHub.

> ⚠️ En production, Argo CD vérifie l'empreinte du serveur Git (`known_hosts`). On s'en dispense ici (`insecure`), comme pour le lab Ansible.
