# Les outils de Kori pour le cluster : l'entraînement (Job, CronJob) et le générateur de trafic.
# Le code et les données sont dans l'image : un Job ne doit rien attendre d'un poste de travail.
FROM python:3.12-slim
ENV HOME=/tmp PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 GIT_PYTHON_REFRESH=quiet PYTHONUNBUFFERED=1 USER=kori
WORKDIR /travail
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY entrainer.py trafic.py ./
COPY donnees donnees
USER 10001
