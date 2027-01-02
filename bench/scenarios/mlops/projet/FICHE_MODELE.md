# Fiche du modèle : risque-credit

## Usage prévu

Estimer la probabilité qu'une demande de microcrédit de Kori Microfinance ne soit pas remboursée, pour **aider** l'agent d'agence à décider. Au-delà de 0,35 (`KORI_SEUIL_REFUS`, fixé par la direction des risques), l'API propose un refus ; l'agent peut toujours demander un second avis.

Hors usage : fixer le taux d'intérêt d'un client, noter des entreprises ou des montants au-delà de 5 000 000 F CFA, décider sans agent.

## Données

- Entraînement : `donnees/prets_v2.csv`, 5 500 prêts (l'historique de 2025 et 1 500 prêts de la saison sèche, avec leur issue). L'empreinte SHA-256 est l'étiquette `donnees_sha256` du run MLflow.
- Variables : âge, ville, secteur d'activité, revenu mensuel, montant, durée, prêts déjà remboursés, groupe solidaire.
- Le sexe des emprunteurs n'est pas utilisé, et n'est pas dans les données.
- Données synthétiques pour ce cours.

## Performance

Gradient boosting (150 arbres de profondeur 2), graine 42.

| Jeu | AUC |
|---|---|
| `evaluation_recente.csv` (600 prêts d'après la saison sèche) | 0,85 |
| `evaluation.csv` (600 prêts d'une période ordinaire) | 0,80 |

L'ancien champion, entraîné sans la saison sèche, faisait 0,83 sur les prêts récents.

## Équité et segments

AUC par secteur sur les prêts récents : agriculture 0,85 (236 prêts), commerce 0,85 (156 prêts), en progrès sur l'ancien champion. Ne pas perdre plus de 0,03 sur un secteur d'au moins 100 prêts est une condition de la promotion.

Les petits secteurs sont trop peu représentés pour juger sur un seul jeu : l'élevage passe de 0,88 à 0,83, mais sur 53 prêts seulement. À suivre dans la durée, avec les issues des prochains prêts.

Non mesuré : l'équité entre femmes et hommes (l'attribut n'est pas collecté). Le secteur est lié au sexe chez Kori : à mesurer dès que la donnée est disponible, avec le taux d'accord par groupe.

## Limites

- Le modèle a appris sur un an et une saison sèche : une année de sécheresse plus sévère, ou une autre crise, sort de ce qu'il connaît. La dérive est surveillée (`derive.py`, alerte `KoriTauxDeRefusEleve`).
- L'issue d'un prêt n'est connue qu'à son échéance : la performance réelle se mesure avec des semaines de retard.
- Un client sans historique (`prets_anterieurs` à 0) est jugé surtout sur le poids de sa mensualité.

## Contact

Équipe données de Kori. Réentraînement et retour arrière : voir `RUNBOOK.md`.
