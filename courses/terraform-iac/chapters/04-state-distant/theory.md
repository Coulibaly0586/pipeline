## Le state

Le **state** (`terraform.tfstate`) est la mémoire de Terraform : la correspondance entre chaque ressource du code et l'objet réel (son identifiant). Sans lui, Terraform ne sait pas ce qu'il a créé.

Sur un poste, il pose trois problèmes en équipe :

1. **pas partagé** : un collègue ne voit pas l'infrastructure que tu as créée ;
2. **pas verrouillé** : deux `apply` simultanés corrompent l'infrastructure ;
3. **sensible** : il contient des valeurs en clair (mots de passe, clés).

## Les backends

Un **backend** range le state ailleurs, partagé et **verrouillé** pendant chaque opération :

| Backend | Où |
|---|---|
| `s3` | un bucket S3 (ou compatible), verrouillage natif |
| `azurerm`, `gcs` | les équivalents Azure et Google |
| `pg` | une base **PostgreSQL**, verrouillage par la base |
| HCP Terraform | le service de HashiCorp |

Ici, PostgreSQL, que tu connais par le cours Docker. Le backend se **configure partiellement** : le bloc reste vide dans le code, et la chaîne de connexion vient de la variable d'environnement `PG_CONN_STR`. **Aucun identifiant dans Git.**

## Les commandes du state

```bash
terraform state list                       # les ressources suivies
terraform state show docker_container.memo # le détail d'une ressource
terraform state mv …                       # renommer sans recréer (voir aussi moved, chapitre 5)
terraform state rm …                       # oublier une ressource sans la détruire
```

> ⚠️ On ne modifie **jamais** le state à la main : toujours avec ces commandes, ou avec des blocs `moved`, `import` et `removed` dans le code.
