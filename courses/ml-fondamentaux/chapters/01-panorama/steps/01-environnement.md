---
title: Le projet, et un environnement pour le machine learning
points: 40
checks:
  - name: "L'export de Kori est là : donnees/prets_bruts.csv, avec son en-tête"
    run: |-
      head -n 1 donnees/prets_bruts.csv | cut -d, -f1,13
    expect:
      equals: "id_pret,defaut"
  - name: "L'image ml-bases contient pandas 3.1.2, scikit-learn 1.10.0 et matplotlib 3.11.2"
    run: |-
      docker run --rm ml-bases python -c "import pandas, sklearn, matplotlib; print(pandas.__version__, sklearn.__version__, matplotlib.__version__)"
    expect:
      equals: "3.1.2 1.10.0 3.11.2"
  - name: "./py lance Python dans l'image, depuis ~/ml-bases"
    run: |-
      ./py -c "import os; print(os.getcwd(), 6 * 7)"
    expect:
      equals: "/travail 42"
hints:
  - "./py : Permission denied : rends-le exécutable avec chmod +x py."
  - "« Unable to find image 'ml-bases' » : l'image n'est pas construite (docker build -t ml-bases .)."
---

Récupère le projet dans `~/ml-bases` :

```bash
mkdir -p ~/ml-bases && cd ~/ml-bases
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/ml-bases-kori
cp -r /tmp/pipeline/projets/ml-bases-kori/. . && rm -rf /tmp/pipeline
cat README.md
```

Les bibliothèques du cours, aux versions exactes, dans `requirements.txt` :

```text
pandas==3.1.2
scikit-learn==1.10.0
matplotlib==3.11.2
pyyaml==6.0.5
```

| Bibliothèque | Son rôle |
|---|---|
| **pandas** | lire, filtrer, regrouper des tableaux de données |
| **scikit-learn** | préparer les données, entraîner et évaluer des modèles |
| **matplotlib** | tracer des graphiques |
| **pyyaml** | lire des fichiers YAML |

L'environnement, dans une image Docker : le même pour tout le monde, sans rien installer sur ta machine. Le `Dockerfile` :

```dockerfile
FROM python:3.12-slim
ENV HOME=/tmp PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 MPLCONFIGDIR=/tmp
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
WORKDIR /travail
```

```bash
docker build -t ml-bases .
```

Pour ne pas retaper la commande Docker à chaque fois, un petit script `py` lance Python dans l'image, sur le dossier courant, sous ton utilisateur :

```bash
cat > py <<'SCRIPT'
#!/bin/sh
# Lance Python dans l'image ml-bases, sur le dossier courant, sous ton utilisateur
exec docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/travail" ml-bases python "$@"
SCRIPT
chmod +x py
./py -c "import sklearn; print('scikit-learn', sklearn.__version__)"
```

À partir de maintenant, `./py mon_script.py` lance un script du cours.
