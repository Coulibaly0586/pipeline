## La situation

Tes scripts marchent, mais ils sont éparpillés : `nettoyer.py`, `commun.py`, `validation.py`, `seuil.py`, `equite.py`, à lancer dans le bon ordre, avec des fichiers intermédiaires. La direction de Kori veut décider si le modèle peut aider les agents de crédit, et l'équipe technique veut pouvoir le reprendre pour le mettre en production (c'est l'objet du cours MLOps).

La demande :

> Je veux un seul programme qui refait tout, depuis l'export, et qui donne les mêmes chiffres à chaque fois. Et une fiche qui me dit, sans jargon, ce que vaut le modèle, à quel seuil l'utiliser, s'il est juste envers nos clientes et nos clients, et ce qu'il ne sait pas faire.

## Le cahier des charges

**Le script** (`modele_kori.py`, à la racine de `~/ml-bases`) :

- part de l'export brut `donnees/prets_bruts.csv`, et le nettoie lui-même (doublons, revenus impossibles) ;
- n'utilise comme entrée ni la fuite (`relance_envoyee`), ni la variable sensible (`sexe`) ;
- choisit le modèle **par validation croisée sur l'entraînement**, entre au moins deux candidats ;
- mesure le modèle retenu **une seule fois** sur le test ;
- choisit le seuil de moindre coût (un défaut manqué : 300 000 F CFA, un bon client refusé : 80 000 F CFA) ;
- mesure le taux d'accord des femmes et des hommes à ce seuil ;
- écrit tout dans `resultats.json`, avec ces clés :

| Clé | Contenu |
|---|---|
| `nb_prets` | le nombre de prêts après nettoyage |
| `variables` | la liste des variables d'entrée du modèle |
| `modele` | le nom du modèle retenu |
| `auc_validation_croisee` | son AUC en validation croisée |
| `auc_test` | son AUC sur le test |
| `seuil` | le seuil retenu |
| `cout_test_fcfa` | le coût des erreurs sur le test : `seuil_retenu` et `seuil_0_5` |
| `taux_accord_par_sexe` | `F` et `M` |
| `ratio_accord_sexe` | le plus petit taux d'accord divisé par le plus grand |

Deux lancements de suite doivent donner **exactement** le même `resultats.json`.

**La fiche du modèle** (`FICHE_MODELE.md`), une section pour chacun de ces sujets :

- l'**usage** prévu, et ce pour quoi le modèle n'est pas fait ;
- les **données** : d'où elles viennent, ce qui a été nettoyé, et les variables écartées (avec la raison) ;
- la **performance** : les AUC, comparées au hasard ;
- le **seuil** et son coût ;
- l'**équité** : les taux d'accord par sexe et par secteur ;
- les **limites** connues.

## Ce qui est vérifié

- `modele_kori.py` part de l'export brut : 4 000 prêts ;
- ni `sexe` ni `relance_envoyee` parmi les variables d'entrée ;
- une AUC de test plausible (entre 0,78 et 0,84 : au-delà, cherche une fuite) ;
- le seuil de 0,30, qui coûte moins cher que 0,5 ;
- le taux d'accord par sexe, et son ratio ;
- deux lancements donnent le même `resultats.json` ;
- la fiche a ses six sections, et donne l'AUC et le ratio chiffrés.

## Quelques pistes

- Tu as déjà écrit chaque morceau : rassemble-les, dans l'ordre, dans des fonctions.
- `json.dump(..., ensure_ascii=False, indent=2)` écrit un JSON lisible, accents compris.
- Pour que le résultat soit identique d'un lancement à l'autre : une graine partout où il y a du hasard (`random_state`), et des valeurs arrondies dans le JSON.
