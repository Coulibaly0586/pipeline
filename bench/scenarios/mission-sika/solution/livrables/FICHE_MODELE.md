# Fiche modèle : detection-fraude

## Usage prévu

Noter chaque transaction Sika (transfert, paiement, retrait, dépôt ; USSD ou application) au moment où elle est demandée, et la bloquer si son score atteint le seuil. Le blocage est suivi d'un contrôle par le service client.

À proscrire : noter un client (sa solvabilité, sa fiabilité) ; décider sans recours humain d'une sanction ; l'utiliser sur un autre service de paiement sans réentraînement.

## Données

- `transactions.csv` : 30 000 transactions historiques, 443 fraudes (1,5 %).
- `campagne_etiquetee.csv` : 6 000 transactions de la campagne d'hameçonnage, 268 fraudes (4,5 %).
- Empreintes dans `donnees/SHA256SUMS`, et sur chaque course MLflow (étiquette `donnees_sha256`). Aucune donnée personnelle.

## Performance

Champion : **version {{VERSION}}**, boosting d'arbres (GradientBoosting, 200 arbres de profondeur 3, graine 42).

| Données d'évaluation | PR-AUC | ussd | application |
|---|---|---|---|
| `evaluation_recente.csv` (après la campagne) | 0,570 | 0,676 | 0,538 |
| `evaluation.csv` (avant la campagne) | 0,624 | 0,628 | 0,643 |

L'ancien champion (régression logistique) faisait 0,347 sur les transactions récentes.

## Limites

- Les fraudes qui imitent parfaitement le client (montant habituel, pas de rafale) restent difficiles : sur la campagne, 45 % passent encore.
- Le modèle n'a vu qu'une seule campagne d'hameçonnage : une méthode nouvelle le surprendra de la même façon.
- Les étiquettes arrivent avec les réclamations : les fraudes jamais signalées ne sont pas apprises.
- Il ne connaît ni le téléphone, ni la localisation : un changement d'appareil, signal classique de fraude, lui échappe.

## Décision

Seuil : **{{SEUIL}}**, choisi par `choisir_seuil.py` sur `evaluation_recente.csv` : le coût total le plus bas (fraudes manquées à leur montant, 5 000 F CFA par blocage à tort) parmi les seuils qui bloquent au plus 5 % des transactions. Attendu : un rappel de 0,53 et 4,9 % de transactions bloquées.
