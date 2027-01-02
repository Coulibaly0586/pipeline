## La démarche

Trois documents pour trois lecteurs : le runbook pour l'équipe d'astreinte (des commandes), la fiche modèle pour l'équipe fraude et l'audit (ce que vaut le modèle, et ses limites), le compte rendu pour Awa (des F CFA).

## Le runbook

````markdown
# Runbook : la détection de fraude de Sika

Tout se lance depuis `~/sika`. `outil` est un raccourci :

```bash
outil() { docker compose run --rm -T outils "$@"; }
```

## Démarrer

```bash
docker compose up -d --build --wait         # MLflow, l'API, Prometheus
curl -s http://127.0.0.1:5020/health         # OK
curl -s http://127.0.0.1:8020/sante          # la version servie et le seuil
```

Prometheus : http://127.0.0.1:9097 (la cible sika-api doit être « up »). Chaque décision est dans `journal/decisions.jsonl`.

## Réentraîner

Quand de nouvelles transactions étiquetées arrivent (`donnees/nouvelles.csv`, empreinte ajoutée à `donnees/SHA256SUMS`) :

```bash
outil python entrainement/entrainer.py --algo boosting --donnees donnees/transactions.csv donnees/nouvelles.csv
outil python entrainement/entrainer.py --algo logistique --donnees donnees/transactions.csv donnees/nouvelles.csv
outil python entrainement/promouvoir.py <version> --evaluation donnees/evaluation_recente.csv   # chaque candidat
outil python entrainement/choisir_seuil.py --evaluation donnees/evaluation_recente.csv          # si un candidat est promu
curl -s -X POST http://127.0.0.1:8020/recharger
git add decision.yaml donnees && git commit -m "Nouveau champion vN, seuil recalculé"
```

Toujours évaluer sur les transactions les plus récentes. Si la barrière refuse : ne pas forcer, lire le motif.

## Revenir en arrière

```bash
# 1. l'alias champion sur la version precedent (MLflow, page du modèle, ou :)
p=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=precedent' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])")
curl -s -X POST -H 'Content-Type: application/json' -d "{\"name\": \"detection-fraude\", \"alias\": \"champion\", \"version\": \"$p\"}" http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias
# 2. le seuil de cette version : le decision.yaml du commit d'avant
git log --oneline -- decision.yaml
git checkout <commit> -- decision.yaml
# 3. recharger, et vérifier
curl -s -X POST http://127.0.0.1:8020/recharger
curl -s http://127.0.0.1:8020/sante          # version = precedent, seuil = celui du commit
```

## Surveiller

- **Alerte Prometheus `TauxDeBlocageAnormal`** (plus de 5 % de transactions bloquées sur 10 minutes) : attaque en cours, ou modèle qui déraille. Regarder `/sante` (version servie), le journal (quelles transactions sont bloquées), prévenir l'équipe fraude. Si un changement de modèle vient d'avoir lieu : revenir en arrière.
- **Le rappel**, dès que l'équipe fraude envoie les issues d'un lot :

```bash
outil python entrainement/performance_reelle.py --issues donnees/issues_<lot>.csv
```

  Code 1 et `ALERTE` : le modèle arrête moins de 45 % des fraudes. Demander à l'équipe fraude des transactions récentes étiquetées, puis réentraîner (ci-dessus).
````

## La fiche modèle

```markdown
# Fiche modèle : detection-fraude

## Usage prévu

Noter chaque transaction Sika (transfert, paiement, retrait, dépôt ; USSD ou application) au moment où elle est demandée, et la bloquer si son score atteint le seuil. Le blocage est suivi d'un contrôle par le service client.

À proscrire : noter un client (sa solvabilité, sa fiabilité) ; décider sans recours humain d'une sanction ; l'utiliser sur un autre service de paiement sans réentraînement.

## Données

- `transactions.csv` : 30 000 transactions historiques, 443 fraudes (1,5 %).
- `campagne_etiquetee.csv` : 6 000 transactions de la campagne d'hameçonnage, 268 fraudes (4,5 %).
- Empreintes dans `donnees/SHA256SUMS`, et sur chaque course MLflow (étiquette `donnees_sha256`). Aucune donnée personnelle.

## Performance

Champion : **version 6**, boosting d'arbres (GradientBoosting, 200 arbres de profondeur 3, graine 42).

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

Seuil : **0,07**, choisi par `choisir_seuil.py` sur `evaluation_recente.csv` : le coût total le plus bas (fraudes manquées à leur montant, 5 000 F CFA par blocage à tort) parmi les seuils qui bloquent au plus 5 % des transactions. Attendu : un rappel de 0,53 et 4,9 % de transactions bloquées.
```

## Le compte rendu

```markdown
# Compte rendu : la détection de fraude, de zéro à la production

## Ce qui est en place

- Un service de scoring appelé par la plateforme pour chaque transaction : il répond « bloquer » ou « laisser », et garde une trace de chaque décision.
- Un modèle traçable : chaque version connaît ses données (empreinte), son code et ses performances, dans le registre MLflow.
- Aucun modèle n'arrive en production sans passer les tests et la barrière (au moins aussi bon que le modèle en place, sur les mêmes données, sur l'USSD comme sur l'application).
- Une surveillance : une alerte sur le taux de blocage, et la mesure du rappel dès que les réclamations arrivent.

## La campagne

La campagne d'hameçonnage a piégé des clients dans l'application, le soir, avec des montants habituels : le modèle d'origine ne la reconnaissait pas. Sur le lot de la campagne, il n'arrêtait plus que 27 % des fraudes (0,27), contre 56 % une journée ordinaire, sans que le taux de blocage bouge : seule la mesure du rappel l'a révélé. Réentraîné avec 6 000 transactions étiquetées de la campagne, le nouveau modèle en arrête 55 % (0,55) sur le même lot.

## Les chiffres

- Fraudes manquées sur le lot de la campagne (3 000 transactions) : 1 906 900 F CFA avec l'ancien modèle, 1 134 900 F CFA avec le nouveau, soit 772 000 F CFA évités sur un seul lot.
- Taux de blocage avec le nouveau seuil : 4,9 % sur les transactions récentes qui ont servi à le choisir, mais 5,2 % sur le lot de la campagne (156 transactions sur 3 000), légèrement au-dessus de la limite de 5 % du service client. Une journée ordinaire reste à 3,4 %.
- Sur les transactions récentes, le nouveau modèle coûte 5,2 millions de F CFA d'erreurs (fraudes manquées et blocages à tort), contre 6,5 millions au seuil par défaut de 0,5.

## La suite

- Une confirmation par SMS pour les transactions du soir dans l'application : le modèle seul ne rattrapera pas les 45 % de fraudes restantes de la campagne.
- Recevoir les issues chaque semaine, et mesurer le rappel automatiquement (une tâche planifiée qui lance performance_reelle.py).
- Réentraîner chaque mois avec les transactions étiquetées du mois, par le workflow GitHub Actions.
- Ajouter des signaux absents aujourd'hui (changement de téléphone, de carte SIM), en accord avec le délégué à la protection des données.
```

## Les erreurs fréquentes

- **Un runbook en prose.** À 3 heures du matin, on copie des commandes, on ne lit pas des paragraphes.
- **Une fiche modèle sans limites.** C'est la partie qui évite les mauvais usages : le modèle qui sert à noter la solvabilité d'un client, par exemple.
- **Une fiche qui décrit l'ancien champion.** Elle se met à jour à chaque promotion, avec le seuil.
- **Un compte rendu technique.** Awa veut des F CFA et des décisions, pas des PR-AUC.
- **Taire ce qui ne marche pas.** 45 % des fraudes de la campagne passent encore : le dire, et proposer la suite.
