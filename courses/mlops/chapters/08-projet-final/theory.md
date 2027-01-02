> **Sur la carte** : la boucle se referme. La surveillance a vu le problème, le réentraînement le corrige, le retour arrière protège.

## La situation

Trois mois ont passé depuis la saison sèche. Les agences avaient signalé beaucoup de refus, et ton calcul de dérive avait montré pourquoi : les revenus des agriculteurs avaient chuté, et ils empruntaient davantage.

Les issues de ces prêts sont maintenant connues : `donnees/saison_seche_etiquetee.csv` contient 1 500 prêts de la saison sèche, avec leur colonne `defaut`. Le constat est sans appel : les agriculteurs ont bien plus souvent fait défaut que le modèle ne le prévoyait. C'est une **dérive du concept**, et seul un réentraînement la corrige.

La direction des risques te confie la suite :

> Mets à jour le modèle avec ce qu'on a appris de la saison sèche. Mais je ne veux pas d'un modèle qui fait moins bien que l'actuel sur les clients d'aujourd'hui. Et si le nouveau pose problème, je veux qu'on revienne à l'ancien en une minute, sans attendre un déploiement.

## Le cahier des charges

**Réentraîner** (`reentrainer.sh`, à la racine de `~/kori`) :

- assemble l'historique (`donnees/prets.csv`) et la saison sèche étiquetée dans `donnees/prets_v2.csv`, avec **un seul** en-tête ;
- passe par la CI du chapitre 4 : les tests (sur `prets_v2.csv`), l'entraînement, puis la barrière de promotion ;
- la comparaison se fait sur **`donnees/evaluation_recente.csv`** : 600 prêts d'après la saison sèche, les clients d'aujourd'hui ;
- en cas de promotion, l'API sert le nouveau champion sans redémarrer.

**Revenir en arrière** (`retour_arriere.sh`) :

- le champion redevient la version `precedent`, et l'API la recharge ;
- relancer le script annule le retour arrière ;
- aucune image reconstruite, aucun conteneur redémarré.

**Transmettre** (`RUNBOOK.md`) : la personne d'astreinte doit savoir, sans toi :

- vérifier l'état du service et la version servie ;
- mesurer la dérive (avec `derive.py`) et l'interpréter ;
- quand les issues des prêts arrivent, mesurer la vraie performance (avec `performance_reelle.py`) ;
- réentraîner (avec `reentrainer.sh`), et comprendre un refus de promotion ;
- revenir en arrière (avec `retour_arriere.sh`).

Une section pour la dérive, une pour le retour arrière, au minimum.

**Documenter le modèle** (`FICHE_MODELE.md`) : la *fiche du modèle* (*model card*), que lisent la direction des risques, un auditeur, ou l'équipe qui reprendra le modèle. Une section pour chacun de ces sujets :

- l'**usage** prévu (et ce pour quoi le modèle n'est pas fait) ;
- les **données** d'entraînement ;
- la **performance**, avec les AUC mesurées ;
- l'**équité** : les résultats par segment, et ce qui n'est pas mesuré ;
- les **limites** connues.

## Ce qui est vérifié

- `prets_v2.csv` : 5 500 prêts, un seul en-tête ;
- le champion a été entraîné sur `prets_v2.csv` (son empreinte le prouve), et promu par la barrière ;
- sur les prêts récents, le champion bat la version `precedent` d'au moins 0,01 d'AUC ;
- l'API sert le champion ;
- `retour_arriere.sh` fait l'aller-retour, et l'API suit à chaque fois ;
- le runbook couvre la dérive, le réentraînement et le retour arrière ;
- la fiche du modèle a ses cinq sections, et donne des AUC chiffrées.

## Quelques pistes

- L'API REST de MLflow se parle avec `curl` : `GET /api/2.0/mlflow/registered-models/alias?name=…&alias=…` pour lire un alias, `POST /api/2.0/mlflow/registered-models/alias` (JSON : `name`, `alias`, `version`) pour le poser.
- `tail -n +2` saute la première ligne d'un fichier.
- Pour aller plus loin que le cahier des charges : confie `prets_v2.csv` à DVC (`dvc add`, `dvc push`), et lance le réentraînement par le flux Prefect `reentrainement/a-la-demande`, avec ses paramètres (`--param donnees=… --param evaluation=…`).
- Le retour arrière n'a besoin ni de Python ni de l'image d'entraînement : deux alias à échanger, et un `POST /recharger`.
