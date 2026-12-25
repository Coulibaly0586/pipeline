## Variables

Une même configuration doit servir plusieurs environnements (formation, préproduction, production) : ce qui change devient une **variable**.

```hcl
variable "port_public" {
  type        = number
  default     = 8090
  description = "…"
  validation {
    condition     = var.port_public >= 1024 && var.port_public <= 65535
    error_message = "…"
  }
}
```

On l'utilise avec `var.port_public`. Une **validation** refuse une valeur dès le `plan`, avec un message clair, au lieu d'une erreur obscure de l'API.

## Fournir les valeurs

Par ordre de priorité croissante :

| Source | Exemple |
|---|---|
| la valeur `default` | `default = 8090` |
| `terraform.tfvars` (chargé automatiquement) | `environnement = "terraform"` |
| un fichier choisi | `terraform plan -var-file=production.tfvars` |
| la ligne de commande | `terraform plan -var port_public=9000` |
| l'environnement | `TF_VAR_port_public=9000` |

> ⚠️ Une variable sensible (mot de passe) se déclare avec `sensitive = true` : elle est masquée dans le plan et les journaux. Mais elle reste **en clair dans le state** : c'est pourquoi le state se protège (chapitre 4).

## Outputs

Un **output** expose une valeur après `apply` : une adresse, un identifiant. On le lit avec `terraform output`, et un autre module ou un script peut s'en servir (`terraform output -raw url`).

L'organisation classique d'un dossier Terraform : `main.tf`, `variables.tf`, `outputs.tf`, `terraform.tfvars`.
