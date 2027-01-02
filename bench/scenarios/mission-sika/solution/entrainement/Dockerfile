# L'outillage du modèle : entraîner, évaluer, promouvoir, choisir le seuil, mesurer en production.
# Le code et les données ne sont pas dans l'image : on les monte dans /travail.
FROM python:3.12-slim
ENV HOME=/tmp PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 GIT_PYTHON_REFRESH=quiet
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
WORKDIR /travail
