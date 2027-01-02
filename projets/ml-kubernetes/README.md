# Kori sur Kubernetes : les images de départ

Le projet de départ du cours **ML sur Kubernetes**. Il contient le code de Kori Microfinance (entreprise fictive, données synthétiques), prêt à être mis en image : le cours porte sur le cluster, pas sur le modèle.

| Dossier | Rôle |
|---|---|
| `api/` | l'image `kori-api` : `service.py` sert le modèle (`/predire`, `/sante`, `/pret`, `/metrics/`) ; `telecharger.py`, lancé par l'init container, copie une version du registre MLflow dans `/modele` |
| `outils/` | l'image `kori-outils` : `entrainer.py` entraîne et enregistre une version du modèle ; `trafic.py` simule les clients et résume erreurs, latence et taux de refus |
| `outils/donnees/` | `prets.csv`, `prets_v2.csv` (avec la saison sèche), `evaluation.csv` (mis de côté pour comparer les versions), `lot_normal.csv` (les demandes envoyées par `trafic.py`) |

Les manifestes Kubernetes ne sont pas ici : tu les écris pendant le cours.

Les deux conteneurs tournent sans privilèges (UID 10001). Les versions des bibliothèques sont figées dans chaque `requirements.txt`, et scikit-learn est la même des deux côtés : un modèle se recharge avec la version qui l'a produit.
