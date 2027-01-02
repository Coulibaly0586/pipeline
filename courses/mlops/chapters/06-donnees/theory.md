> **Sur la carte** : les données, tout à gauche. Jusqu'ici, une empreinte SHA-256 disait *quelles* données avaient servi ; maintenant, on peut aussi les **retrouver**, et les refuser quand elles sont fausses.

## Le problème : Git n'est pas fait pour les données

Le chapitre 1 a noté l'empreinte des données dans chaque entraînement : on sait **sur quoi** un modèle a appris. Mais si `prets.csv` est écrasé par un nouvel export, on ne sait plus **le retrouver**. Et on ne peut pas tout mettre dans Git :

- un fichier de données fait vite des centaines de mégaoctets, voire des téraoctets ;
- Git garde chaque version dans son historique, pour toujours, sur chaque poste qui clone ;
- certaines données sont personnelles : elles n'ont rien à faire dans un dépôt partagé.

## DVC : Git pour l'empreinte, un stockage pour les fichiers

**DVC** (*Data Version Control*) sépare les deux :

| Où | Quoi |
|---|---|
| **Git** | un petit fichier `prets.csv.dvc` : l'empreinte (md5) et la taille du fichier |
| **le cache** (`.dvc/cache`) | une copie locale de chaque version, rangée par empreinte |
| **le stockage distant** (*remote*) | la même chose, partagée par l'équipe : un dossier, S3, MinIO, Google Drive… |

```text
dvc add donnees/prets.csv     # calcule l'empreinte, écrit prets.csv.dvc, ajoute prets.csv au .gitignore
git add donnees/prets.csv.dvc && git commit -m "Données de janvier"
dvc push                       # envoie le fichier au stockage
```

Un collègue qui clone le dépôt fait `dvc pull` : DVC lit les empreintes des fichiers `.dvc`, et télécharge **exactement** ces versions. Revenir à un commit d'il y a six mois, puis `dvc checkout`, redonne les données de l'époque.

Le couple **commit Git + empreinte des données** suffit alors à refaire n'importe quel modèle passé. C'est la vraie reproductibilité.

## Valider avant d'entraîner

Le chapitre 4 teste les données avec pytest. Un **schéma** va plus loin : il décrit, colonne par colonne, ce qu'un fichier a le droit de contenir, et il sert partout où des données entrent (entraînement, lots, nouvelles issues).

**pandera** écrit ce schéma en Python :

```python
pa.DataFrameSchema({
    "age": pa.Column(int, pa.Check.in_range(18, 75)),
    "secteur_activite": pa.Column(str, pa.Check.isin(SECTEURS)),
}, strict=True)
```

Deux réglages comptent :

- `strict=True` : une colonne en trop ou en moins est une erreur (un export qui a décalé les colonnes) ;
- `lazy=True` à la validation : pandera rassemble **toutes** les erreurs au lieu de s'arrêter à la première. On corrige l'export en une fois.

Un schéma attrape ce qu'aucun modèle ne signale : un âge de 12 ans, un secteur mal orthographié, une durée de 0 mois, un revenu avec deux zéros de trop. Le modèle, lui, aurait appris ces valeurs sans broncher.

## Le pipeline : dvc.yaml

DVC décrit aussi les **étapes** qui mènent des données au modèle, avec leurs entrées (`deps`) et leurs sorties (`outs`) :

```yaml
stages:
  valider:
    cmd: python entrainement/valider.py donnees/prets.csv > validation.txt
    deps: [entrainement/valider.py, donnees/prets.csv]
    outs: [validation.txt]
  entrainer:
    cmd: python entrainement/entrainer.py --donnees donnees/prets.csv
    deps: [validation.txt, entrainement/entrainer.py, donnees/prets.csv]
```

`dvc repro` exécute les étapes dans l'ordre, et écrit dans `dvc.lock` l'empreinte de chaque entrée et sortie. Au lancement suivant, une étape dont rien n'a changé est **sautée**. Nouvel export : tout est relancé. Seul le code d'entraînement a changé : la validation est sautée, l'entraînement relancé.

`validation.txt` en entrée de l'entraînement fait le lien : l'entraînement ne peut pas partir sur des données qui n'ont pas passé le schéma.

## Aller plus loin

- **lakeFS** versionne tout un lac de données (des milliers de fichiers) avec des branches, comme Git.
- Un **feature store** (Feast, Tecton, ou celui des clouds) range les variables prêtes à l'emploi (« nombre de prêts remboursés sur 12 mois »), calculées une fois et servies à l'identique à l'entraînement et en production. Il devient utile quand plusieurs modèles partagent les mêmes variables.
- **Great Expectations** est une autre bibliothèque de validation, orientée rapports.
