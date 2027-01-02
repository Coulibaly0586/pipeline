# Sika : la détection de fraude, de zéro

Le projet de départ de la mise en situation **Sika : un projet MLOps de A à Z**.

Sika (entreprise fictive, données synthétiques) est un service de paiement mobile en Côte d'Ivoire : ses clients s'envoient de l'argent, paient et retirent depuis leur téléphone, par USSD ou par l'application. Une petite partie des transactions sont des fraudes : un compte volé, un client piégé par un faux agent. Il n'existe encore **aucun modèle** : tout est à construire.

| Fichier | Rôle |
|---|---|
| `donnees/transactions.csv` | l'historique : 30 000 transactions et leur issue (`fraude` : 1 si la transaction était frauduleuse) |
| `donnees/evaluation.csv` | 8 000 transactions mises de côté, pour comparer les modèles sur les mêmes données |
| `donnees/lot_jour.csv` | 3 000 transactions d'une journée ordinaire (sans issue : elles viennent d'arriver) |
| `donnees/lot_campagne.csv` | 3 000 transactions pendant une campagne d'hameçonnage |
| `donnees/issues_lot_jour.csv`, `donnees/issues_lot_campagne.csv` | l'issue des transactions de ces deux lots (`id_transaction`, `fraude`), connue après les réclamations des clients |
| `donnees/campagne_etiquetee.csv` | 6 000 transactions de la campagne, avec leur issue connue deux semaines plus tard |
| `donnees/evaluation_recente.csv` | 8 000 transactions récentes, pour évaluer après la campagne |
| `envoyer_lot.py` | envoie un lot de transactions à l'API, comme la plateforme de paiement (sans dépendance) |
| `generer_donnees.py` | a produit les CSV (graines fixes) : tu n'as pas à le lancer |

Les colonnes d'une transaction : `id_transaction`, `heure` (0 à 23), `type_transaction` (transfert, paiement, retrait, depot), `canal` (ussd, application), `ville`, `montant_fcfa`, `anciennete_compte_jours`, `transactions_24h` (le nombre de transactions du compte dans les 24 heures précédentes), `nouveau_beneficiaire` (Oui, Non), `ratio_montant_habituel` (le montant divisé par le montant habituel du compte).

Les données sont synthétiques : les villes sont réelles, les clients ne le sont pas. Aucune donnée personnelle (nom, numéro de téléphone) : un modèle de fraude n'en a pas besoin pour apprendre.
