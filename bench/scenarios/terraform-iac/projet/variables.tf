variable "equipes" {
  description = "Les équipes qui ont chacune leur Mémo de recette"
  type        = set(string)
  default     = ["alpha", "beta"]

  validation {
    condition     = length(var.equipes) > 0
    error_message = "Il faut au moins une équipe."
  }
}

variable "port_public" {
  description = "Port de nginx sur la machine"
  type        = number
  default     = 8091

  validation {
    condition     = var.port_public >= 1024 && var.port_public <= 65535
    error_message = "Le port doit être entre 1024 et 65535."
  }
}
