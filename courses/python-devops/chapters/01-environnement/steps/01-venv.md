---
title: Mémo, et un environnement virtuel
points: 40
checks:
  - name: "Mémo répond sur le port 8098"
    run: |-
      curl -s http://127.0.0.1:8098/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Un environnement virtuel dans .venv"
    run: |-
      .venv/bin/python -c "import sys; print(sys.prefix != sys.base_prefix)"
    expect:
      equals: "True"
  - name: "requirements.txt fige requests à la version 2.32.3"
    run: |-
      grep -cx 'requests==2.32.3' requirements.txt
    expect:
      equals: "1"
  - name: "requests est installé dans l'environnement, à cette version"
    run: |-
      .venv/bin/python -c "import requests; print(requests.__version__)"
    expect:
      equals: "2.32.3"
  - name: ".venv est exclu de Git (.gitignore)"
    run: |-
      grep -cxE '\.venv/?' .gitignore
    expect:
      equals: "1"
hints:
  - "« No module named venv » ou ensurepip absent : sudo apt install -y python3-venv"
  - "pip install -r requirements.txt installe exactement ce que dit le fichier."
---

Récupère Mémo (la version du cours Linux, sans dépendance) et démarre-le en arrière-plan, sur le port 8098 :

```bash
mkdir -p ~/memo-py && cd ~/memo-py
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/linux-serveur
cp -r /tmp/pipeline/projets/linux-serveur app && rm -rf /tmp/pipeline
MEMO_PORT=8098 MEMO_DATA_DIR="$HOME/memo-py/data" nohup python3 app/memo.py > memo.log 2>&1 &
sleep 1 && curl -s http://127.0.0.1:8098/sante
```

Prépare l'environnement de memoctl :

- un environnement virtuel dans `~/memo-py/.venv` ;
- un `requirements.txt` qui fige `requests==2.32.3`, installé dans cet environnement ;
- un `.gitignore` qui exclut `.venv/` (et `__pycache__/`).

```bash
cd ~/memo-py
git init -q 2> /dev/null || true
python3 -m venv .venv
.venv/bin/pip --version
```

> Si ta machine redémarre, Mémo s'arrête : relance la ligne `nohup` depuis `~/memo-py`.
