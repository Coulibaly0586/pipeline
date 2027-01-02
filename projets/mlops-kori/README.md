# Kori Microfinance : le modèle de risque de crédit

Le projet de départ du cours **MLOps : du notebook à la production**.

Kori Microfinance (entreprise fictive, données synthétiques) prête de petites sommes aux commerçants, artisans et agriculteurs de Côte d'Ivoire. Aïcha, sa data scientist, a écrit un modèle qui estime le risque qu'un prêt ne soit pas remboursé. Il tourne dans son notebook, sur son ordinateur. Ton travail : le mettre en production, et l'y garder fiable.

| Fichier | Rôle |
|---|---|
| `notebook_aicha.py` | l'export du notebook d'Aïcha : le point de départ, pas reproductible |
| `donnees/prets.csv` | l'historique : 4 000 prêts et leur issue (`defaut` : 1 si non remboursé) |
| `donnees/evaluation.csv` | 600 prêts mis de côté, pour comparer les modèles sur les mêmes données |
| `donnees/lot_normal.csv` | 400 demandes d'un mois ordinaire (sans issue : elles viennent d'arriver) |
| `donnees/lot_saison_seche.csv` | 400 demandes pendant la saison sèche |
| `donnees/issues_lot_normal.csv`, `donnees/issues_lot_saison_seche.csv` | l'issue des prêts de ces deux lots (`id_pret`, `defaut`), connue à leur échéance |
| `donnees/saison_seche_etiquetee.csv` | 1 500 prêts de la saison sèche, avec leur issue connue trois mois plus tard |
| `donnees/evaluation_recente.csv` | 600 prêts récents, pour évaluer après la saison sèche |
| `envoyer_lot.py` | envoie un lot de demandes à l'API, comme les agences (sans dépendance) |
| `generer_donnees.py` | a produit les CSV (graine fixe) : tu n'as pas à le lancer |

Les données sont synthétiques : les noms de villes et de secteurs sont réels, les clients ne le sont pas. Le sexe des emprunteurs n'y figure pas : un modèle de crédit n'a pas à s'en servir.
