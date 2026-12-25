## L'infrastructure as code

Créer des serveurs, réseaux et bases à la main dans une console, c'est lent, non reproductible et impossible à relire. Avec l'**infrastructure as code**, on **décrit** l'infrastructure dans des fichiers texte, versionnés dans Git, relus en pull request, et un outil la crée.

**Terraform** (et son équivalent libre **OpenTofu**, compatible) est **déclaratif** : tu écris l'état voulu, il calcule les actions pour y arriver.

## Les briques

| Notion | Rôle |
|---|---|
| **provider** | un plugin qui parle à une API : AWS, Azure, Scaleway, Kubernetes… et **Docker** |
| **resource** | un objet géré : `docker_container`, `aws_instance`… |
| **state** | le fichier où Terraform note ce qu'il a créé (chapitre 4) |
| **plan** | la liste des changements prévus, **avant** de toucher à quoi que ce soit |

Le langage s'appelle **HCL** :

```hcl
resource "docker_container" "proxy" {   # type, puis nom local
  name  = "memo-proxy"                  # attribut
  image = docker_image.nginx.image_id   # référence : crée une dépendance
}
```

Une **référence** (`docker_image.nginx.image_id`) indique à Terraform l'ordre de création : l'image d'abord, le conteneur ensuite.

## Pourquoi le provider Docker ?

Le cours tourne sur ta VM, **sans compte cloud ni carte bancaire** : le provider Docker crée de vrais réseaux, volumes et conteneurs. Les notions (plan, state, modules) sont **exactement** celles du cloud ; seul le nom des ressources change.

> 💡 Épingle la version du provider (`version = "4.7.0"`) : le fichier `.terraform.lock.hcl`, créé par `init`, fige aussi ses sommes de contrôle. Commite-le.
