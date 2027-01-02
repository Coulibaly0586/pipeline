---
title: Le projet, et un environnement figé
points: 40
checks:
  - name: "Les données de Kori sont là : 4 000 prêts dans donnees/prets.csv"
    run: |-
      wc -l < donnees/prets.csv | tr -d ' '
    expect:
      equals: "4001"
  - name: "Les empreintes des données sont notées dans donnees/SHA256SUMS, et vérifiées"
    run: |-
      sha256sum -c --quiet donnees/SHA256SUMS && grep -c 'donnees/prets.csv$' donnees/SHA256SUMS
    expect:
      equals: "1"
  - name: "requirements.txt fige chaque bibliothèque à une version exacte, dont scikit-learn 1.10.0"
    run: |-
      grep -cvE '^[A-Za-z0-9_.-]+==[0-9][0-9A-Za-z.]*$' entrainement/requirements.txt; grep -cx 'scikit-learn==1.10.0' entrainement/requirements.txt
    expect:
      matches: '^0\n1$'
  - name: "L'image kori-entrainement contient scikit-learn 1.10.0, MLflow et skops"
    run: |-
      docker run --rm kori-entrainement python -c "import sklearn, mlflow, skops; print(sklearn.__version__)"
    expect:
      equals: "1.10.0"
  - name: ".env donne ton UID et ton GID (les conteneurs écriront des fichiers à ton nom)"
    run: |-
      grep -cxE "UID=$(id -u)|GID=$(id -g)" .env
    expect:
      equals: "2"
hints:
  - "sha256sum -c lit les chemins écrits dans le fichier : lance-le depuis ~/kori, là où tu as créé SHA256SUMS."
  - "Une ligne sans == (ou avec >=) dans requirements.txt fait échouer la vérification : chaque version doit être exacte."
  - "docker build -t kori-entrainement entrainement : le dernier mot est le dossier qui contient le Dockerfile."
---

Récupère le projet de Kori Microfinance dans `~/kori` :

```bash
mkdir -p ~/kori && cd ~/kori
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/mlops-kori
cp -r /tmp/pipeline/projets/mlops-kori/. . && rm -rf /tmp/pipeline
git init -q 2> /dev/null || true
cat README.md
```

Les conteneurs vont écrire des fichiers dans ce dossier (modèles, métriques, journaux). Pour qu'ils t'appartiennent, et pas à `root`, note ton UID et ton GID dans `.env` :

```bash
printf 'UID=%s\nGID=%s\n' "$(id -u)" "$(id -g)" > .env
printf 'modeles/\njournal/\n*.pkl\nrapport_derive.json\n' > .gitignore
```

Note l'empreinte de chaque fichier de données :

```bash
sha256sum donnees/*.csv > donnees/SHA256SUMS
cat donnees/SHA256SUMS
```

Écris l'environnement d'entraînement, `entrainement/requirements.txt`, **chaque version figée** :

```text
mlflow-skinny==3.19.0
scikit-learn==1.10.0
pandas==3.1.2
skops==0.16.0
pytest==9.2.0
```

Et son image, `entrainement/Dockerfile` :

```dockerfile
# L'environnement d'entraînement : Python et des bibliothèques aux versions figées.
# Le code et les données ne sont pas dans l'image : on les monte dans /travail.
FROM python:3.12-slim
ENV HOME=/tmp PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 GIT_PYTHON_REFRESH=quiet
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
WORKDIR /travail
```

```bash
docker build -t kori-entrainement entrainement
```

Lance maintenant le notebook d'Aïcha **deux fois**, dans cette image :

```bash
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/travail" kori-entrainement python notebook_aicha.py
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/travail" kori-entrainement python notebook_aicha.py
```

Deux AUC différentes, à partir du même code et des mêmes données. Lequel des deux modèles mettre en production ? Aucun : on ne pourrait pas le reproduire. C'est le problème que règle l'étape suivante.

> `mlflow-skinny` est la version légère du client MLflow (sans le serveur ni l'interface web) : le serveur tournera dans son propre conteneur au chapitre 2.
