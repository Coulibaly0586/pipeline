Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Le réentraînement ne réinvente rien : il assemble les données, puis passe par `ci.sh` (tests, entraînement, barrière).
- La comparaison se fait sur `evaluation_recente.csv` : les clients d'aujourd'hui, que ni l'ancien ni le nouveau modèle n'a vus.
- Le retour arrière échange deux alias et demande à l'API de recharger : ni image reconstruite, ni conteneur redémarré.
- Le runbook dit quoi faire, et aussi quoi ne pas faire : promouvoir à la main, ou comparer des AUC mesurées sur des données différentes.
- La fiche du modèle dit aussi ce qui n'est pas mesuré : l'équité entre femmes et hommes, faute de donnée.

## Les fichiers

`reentrainer.sh` :

```bash
#!/usr/bin/env bash
# reentrainer.sh : l'historique + la saison sèche étiquetée, puis la CI, puis l'API recharge le champion
set -euo pipefail
cd "$(dirname "$0")"
# Un seul en-tête : celui du premier fichier
{ cat donnees/prets.csv; tail -n +2 donnees/saison_seche_etiquetee.csv; } > donnees/prets_v2.csv
sha256sum donnees/prets_v2.csv
./ci.sh donnees/prets_v2.csv donnees/evaluation_recente.csv
curl -sf -X POST http://127.0.0.1:8010/recharger
echo
```

`retour_arriere.sh` :

```bash
#!/usr/bin/env bash
# retour_arriere.sh : le champion et la version « precedent » échangent leur place, puis l'API recharge.
# Le relancer annule le retour arrière.
set -euo pipefail
M=http://127.0.0.1:5010/api/2.0/mlflow
version_de() {
  curl -sf "$M/registered-models/alias?name=risque-credit&alias=$1" \
    | python3 -c 'import json, sys; print(json.load(sys.stdin)["model_version"]["version"])'
}
pointer() {
  curl -sf -X POST -H 'Content-Type: application/json' \
    -d "{\"name\": \"risque-credit\", \"alias\": \"$1\", \"version\": \"$2\"}" "$M/registered-models/alias" > /dev/null
}
precedent=$(version_de precedent) || { echo "aucune version « precedent » : retour arrière impossible" >&2; exit 1; }
champion=$(version_de champion)
pointer champion "$precedent"
pointer precedent "$champion"
echo "champion : v$champion -> v$precedent"
curl -sf -X POST http://127.0.0.1:8010/recharger
echo
```

`RUNBOOK.md` :

```markdown
# Runbook : le modèle de risque de crédit de Kori

Pour la personne d'astreinte. Tout se lance depuis `~/kori`.

## État du service

```bash
curl -s http://127.0.0.1:8010/sante          # la version servie
docker compose ps                             # mlflow, api, prometheus : healthy / running
```

MLflow : http://127.0.0.1:5010 (le registre : modèle `risque-credit`, alias `champion` et `precedent`).
Prometheus : http://127.0.0.1:9095 (alerte `KoriTauxDeRefusEleve`).

## Dérive des données

Symptôme : l'alerte `KoriTauxDeRefusEleve`, ou des agences qui signalent beaucoup de refus.

```bash
docker compose run --rm -T --no-deps entrainement \
  python entrainement/derive.py donnees/prets.csv journal/predictions.jsonl --dernieres 400
```

Une variable au-dessus de 0,2 : les clients ont changé. Le modèle n'est pas « cassé », il juge des clients qu'il n'a jamais vus. On ne réentraîne pas tout de suite : il faut d'abord **l'issue** des nouveaux prêts (remboursés ou non), connue des semaines plus tard.

## Performance réelle

Quand les issues d'un lot de prêts arrivent (un fichier `id_pret,defaut`), rapprocher les décisions du journal de ce qui s'est passé :

```bash
docker compose run --rm -T entrainement \
  python entrainement/performance_reelle.py journal/predictions.jsonl donnees/issues_lot_saison_seche.csv
```

Regarder deux chiffres : l'AUC réelle (le classement) et l'écart entre défaut annoncé et défaut réel (la calibration). Code 1 et `ALERTE` : le modèle sous-estime (ou surestime) le risque de plus de 5 points. Avec un seuil fixe, il accorde trop (ou pas assez) de prêts : c'est le signal pour réentraîner, avec ces issues.

## Réentraîner

Quand les nouveaux prêts ont leur issue (`donnees/saison_seche_etiquetee.csv`) :

```bash
./reentrainer.sh
```

Il assemble l'historique et les nouveaux prêts, lance les tests, entraîne, puis promeut **seulement si** le candidat bat le champion sur `donnees/evaluation_recente.csv`. Refusé : rien ne change en production, et c'est normal.

## Retour arrière

Le nouveau champion se comporte mal (plaintes, taux de refus anormal) :

```bash
./retour_arriere.sh
```

Le champion et la version `precedent` échangent leur place, puis l'API recharge : aucun redéploiement, pas d'image à reconstruire. Relancer le script annule le retour arrière.

## À ne pas faire

- Promouvoir à la main une version qui n'est pas passée par `ci.sh` : elle n'a été ni testée, ni comparée.
- Comparer deux modèles sur des données différentes : l'AUC de validation de chacun ne se compare pas.
- Supprimer le volume `mlflow` : c'est tout l'historique des entraînements et des modèles.
```

`FICHE_MODELE.md` :

```markdown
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
```
