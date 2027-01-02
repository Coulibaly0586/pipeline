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
