## La demande

Une autre équipe veut mettre en production **Relais**, une petite API de webhooks en Python. Avant, l'équipe sécurité (toi) doit l'auditer et la durcir. Personne ne te dit où sont les failles : à toi de les trouver avec les outils du cours, de les corriger, et de poser les barrières qui empêcheront leur retour.

Récupère Relais et son historique, dans `~/relais`, avec les outils du cours :

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/devsecops-relais
cp -r /tmp/pipeline/projets/devsecops-relais ~/relais && rm -rf /tmp/pipeline
cd ~/relais && ./init-historique.sh
cp ~/vigie/outils.sh . && mkdir -p rapports semgrep
```

Relais n'utilise que la bibliothèque standard de Python : `python3 relais.py` le lance sur le port 8000 (arrête Vigie avant, ou ne lance pas Relais : les vérifications testent ses fonctions sans démarrer le serveur).

## Les règles du jeu

- Aucune commande n'est donnée pour l'audit : tout a été vu dans les chapitres 2 à 8.
- Les failles du **code** de Relais ne sont pas celles de Vigie : tes règles Semgrep du chapitre 4 ne les trouveront pas. Écris-en de nouvelles, dans `semgrep/regles.yml`.
- Le service doit continuer à rendre les mêmes services : créer un compte, donner un jeton, importer des webhooks (en **JSON** une fois corrigé).

| Exigence | Chapitre |
|---|---|
| secret dans l'historique | 2 |
| dépendances vulnérables | 3 |
| règles Semgrep, corrections du code | 4 |
| Dockerfile, image | 5, 6 |
| barrières dans un script | 8 |

> 💡 Pour un portfolio : un rapport d'audit vaut autant que les corrections. Écris un `AUDIT.md` : chaque faille, sa gravité, comment tu l'as trouvée, ce que tu as changé, et la barrière qui empêche son retour.
