---
title: Versionner les données avec DVC
points: 40
checks:
  - name: "Les données sont suivies par DVC : Git connaît prets.csv.dvc, pas le fichier lui-même"
    run: |-
      git ls-files --error-unmatch donnees/prets.csv.dvc donnees/evaluation.csv.dvc > /dev/null 2>&1 && ! git ls-files --error-unmatch donnees/prets.csv > /dev/null 2>&1 && echo "suivi par DVC" || git ls-files donnees | head -n 5
    expect:
      equals: "suivi par DVC"
  - name: "Le stockage contient la version exacte de prets.csv, celle de son empreinte"
    run: |-
      md5=$(sed -n 's/^- md5: //p' donnees/prets.csv.dvc); [ -n "$md5" ] && [ -f "../kori-stockage/files/md5/${md5:0:2}/${md5:2}" ] && echo "sauvegardé" || echo "empreinte '$md5' absente du stockage"
    expect:
      equals: "sauvegardé"
  - name: "Le cache local et le stockage sont synchronisés"
    run: |-
      docker compose run --rm -T --no-deps entrainement dvc status --cloud 2> /dev/null | tail -n 1
    expect:
      contains: "in sync"
hints:
  - "« already tracked by SCM » : le fichier est suivi par Git. git rm --cached donnees/prets.csv, puis dvc add."
  - "« getpwuid(): uid not found » : la variable USER manque dans le service entrainement de compose.yaml."
  - "Le stockage est vide : dvc push envoie les fichiers au remote ; dvc remote list doit montrer stockage."
  - "« new: modeles/pipeline/modele.joblib » dans dvc status --cloud : le modèle produit par dvc repro n'est pas encore parti. dvc push."
---

Ajoute DVC et pandera à l'image d'entraînement, à la fin de `entrainement/requirements.txt` :

```text
dvc==3.68.0
pandera==0.37.1
```

Le stockage partagé sera un dossier à côté du projet, `~/kori-stockage`, monté dans le conteneur. Dans `compose.yaml`, complète le service `entrainement` :

```yaml
    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
      USER: kori                          # DVC veut un nom d'utilisateur ; ton UID n'a pas de compte dans l'image
    volumes:
      - .:/travail
      - ../kori-stockage:/stockage        # le stockage des données versionnées (le « remote » DVC)
```

Crée le dossier **avant** (sinon Docker le crée au nom de root), reconstruis l'image, et initialise DVC dans le dépôt Git :

```bash
cd ~/kori
mkdir -p ../kori-stockage
docker compose build entrainement
alias dvc='docker compose run --rm -T --no-deps entrainement dvc'
dvc init
dvc remote add -d stockage /stockage
```

Si les CSV sont déjà suivis par Git, retire-les de Git d'abord (le fichier reste sur le disque), puis confie-les à DVC :

```bash
git rm -r -q --cached donnees/*.csv 2> /dev/null || true
dvc add donnees/prets.csv donnees/evaluation.csv donnees/evaluation_recente.csv donnees/saison_seche_etiquetee.csv
cat donnees/prets.csv.dvc
cat donnees/.gitignore
dvc push
git add .dvc .dvcignore donnees/*.dvc donnees/.gitignore compose.yaml entrainement/requirements.txt
git commit -m "Versionner les données avec DVC"
```

`prets.csv.dvc` tient en cinq lignes : l'empreinte md5 et la taille. C'est tout ce que Git garde. Le fichier lui-même est dans `.dvc/cache` et dans `~/kori-stockage`.

Fais maintenant l'expérience qui compte : **perds** les données, cache compris, et retrouve-les.

```bash
rm donnees/prets.csv && rm -rf .dvc/cache
dvc pull
sha256sum -c donnees/SHA256SUMS        # les empreintes du chapitre 1 : identiques
```

Dans une équipe, le stockage serait un bucket S3 ou MinIO (`dvc remote add -d stockage s3://kori-donnees`), avec les identifiants dans les secrets, et chacun ferait `dvc pull` après `git clone`.
