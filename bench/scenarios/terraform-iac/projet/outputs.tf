output "urls" {
  description = "Adresse du Mémo de chaque équipe, derrière nginx"
  value       = { for e in var.equipes : e => "http://localhost:${var.port_public}/${e}/" }
}
