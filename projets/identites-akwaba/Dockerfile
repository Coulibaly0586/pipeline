# L'atelier du cours : Python, les bibliothèques d'identité, et le client SSH
FROM python:3.12-slim
ENV HOME=/tmp PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/travail:/travail/outils
RUN apt-get update && apt-get install -y --no-install-recommends openssh-client && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
# ssh exige que l'utilisateur ait un nom : l'entrée en donne un à ton numéro d'utilisateur
COPY entree.sh /entree.sh
RUN chmod 755 /entree.sh && chmod 666 /etc/passwd
ENTRYPOINT ["/entree.sh"]
WORKDIR /travail
