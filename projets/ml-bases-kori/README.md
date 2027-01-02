# Kori Microfinance : le premier modèle de risque

Le projet de départ du cours **Les fondamentaux du machine learning**.

Kori Microfinance (entreprise fictive, données synthétiques) prête de petites sommes aux commerçants, artisans, transporteurs et agriculteurs de Côte d'Ivoire. La direction des risques voudrait savoir, au moment d'une demande, si le prêt risque de ne pas être remboursé. Elle te confie l'export de tous les prêts de 2025.

| Fichier | Rôle |
|---|---|
| `donnees/prets_bruts.csv` | l'export brut : un prêt par ligne, et son issue (`defaut` : 1 si non remboursé) |
| `generer_donnees.py` | a produit le CSV (graine fixe) : tu n'as pas à le lancer |

| Colonne | Contenu |
|---|---|
| `id_pret`, `date_demande` | l'identifiant du prêt, la date de la demande |
| `age`, `sexe`, `ville` | l'emprunteur |
| `secteur_activite` | commerce, agriculture, artisanat, transport, restauration, élevage |
| `revenu_mensuel_fcfa`, `montant_pret_fcfa`, `duree_mois` | ses revenus, et le prêt demandé |
| `prets_anterieurs` | le nombre de prêts déjà remboursés chez Kori |
| `groupe_solidaire` | membre d'un groupe de caution mutuelle (Oui / Non) |
| `relance_envoyee` | une relance a été envoyée au client (1) ou non (0) |
| `defaut` | l'issue : 1 si le prêt n'a pas été remboursé |

Un export réel n'est jamais propre : celui-ci non plus. À toi de le découvrir.
