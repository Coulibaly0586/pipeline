# Clinique Akwaba : le labo

Le projet de départ du cours **Les fondamentaux de la cybersécurité**. La Clinique Akwaba est fictive : ses patients, ses courriels et ses adresses sont inventés (graine fixe).

> ⚠️ Le site est **volontairement mal configuré**. Il n'écoute que sur `127.0.0.1` : ne change pas ce réglage, et ne le déploie nulle part.

| Fichier | Rôle |
|---|---|
| `compose.yaml`, `app/serveur.py` | le site de rendez-vous, sur http://127.0.0.1:8040 |
| `config/config.json` | sa configuration, relue à chaque demande : c'est elle que tu corriges |
| `donnees/` | les patients et l'agenda du jour |
| `journaux/acces.log` | le journal de la nuit du 14 septembre 2026 |
| `ordonnances/`, `sauvegardes/` | les ordonnances avec leurs empreintes, et la sauvegarde de la veille |
| `courriels/` | six courriels reçus par l'accueil |
| `vulnerabilites.csv`, `demandes.csv` | des failles à prioriser, des demandes à répartir |
| `outils/hacher.py` | calcule l'empreinte d'un mot de passe |
| `outils/perimetre.py` | dit si une cible est couverte par une autorisation |
| `generer_donnees.py` | a produit les données : tu n'as pas à le lancer |
